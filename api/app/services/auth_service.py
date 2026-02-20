from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from api.app.repositories.user_repository import UserRepository
from api.app.core.security import verify_password, get_password_hash, create_access_token, create_refresh_token
from api.app.models.user import User
from api.app.schemas.user import UserCreate, UserLogin
from api.app.schemas.token import Token
from api.app.services.audit_service import AuditService

class AuthService:
    def __init__(self, session: AsyncSession):
        self.session = session  # <--- STORE SESSION HERE
        self.repo = UserRepository(session)
        self.audit = AuditService(session)

    async def authenticate(self, login_data: UserLogin) -> Token:
        user = await self.repo.get_by_email(login_data.email)
        if not user or not verify_password(login_data.password, user.hashed_password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect email or password",
            )
        if not user.is_active:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Inactive user")

        # --- Log Login Action ---
        await self.audit.log(
            action="LOGIN",
            target_type="User",
            target_id=user.id,
            user_id=user.id
        )
        # --- FIX: COMMIT THE LOG ---
        await self.session.commit()

        return Token(
            access_token=create_access_token(user.id),
            refresh_token=create_refresh_token(user.id),
            token_type="bearer"
        )

    async def register(self, user_in: UserCreate) -> User:
        if await self.repo.get_by_email(user_in.email):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered"
            )
        
        user = User(
            email=user_in.email,
            hashed_password=get_password_hash(user_in.password),
            full_name=user_in.full_name,
            is_active=True
        )
        new_user = await self.repo.create(user)
        
        # --- Log Registration Action ---
        await self.audit.log(
            action="REGISTER",
            target_type="User",
            target_id=new_user.id,
            user_id=new_user.id,
            changes={"email": new_user.email, "name": new_user.full_name}
        )
        # --- FIX: COMMIT THE LOG ---
        await self.session.commit()
        
        return new_user