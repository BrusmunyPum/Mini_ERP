"use client";

import { useEffect, useState, use } from "react";
import { useRouter } from "next/navigation";
import { apiClient } from "@/lib/api";
import PermissionGuard from "@/components/auth/PermissionGuard";
import { Invoice, InvoiceStatus, Payment } from "@/types/invoice";
import { ArrowLeft, CheckCircle, DollarSign, Receipt, AlertCircle, X } from "lucide-react";
import { format } from "date-fns";

export default function InvoiceDetailPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = use(params);
  const router = useRouter();
  const [invoice, setInvoice] = useState<Invoice | null>(null);
  const [payments, setPayments] = useState<Payment[]>([]);
  const [loading, setLoading] = useState(true);
  
  // Payment Modal State
  const [showModal, setShowModal] = useState(false);
  const [paymentAmount, setPaymentAmount] = useState<number | "">("");
  const [paymentRef, setPaymentRef] = useState("");
  const [paymentMethod, setPaymentMethod] = useState("BANK"); // Default to BANK
  const [paymentProcessing, setPaymentProcessing] = useState(false);

  const fetchData = async () => {
    try {
      setLoading(true);
      const invData = await apiClient<Invoice>(`/invoices/${id}`);
      setInvoice(invData);
      setPaymentAmount(invData.amount_due);
      
      // If the backend doesn't nest payments inside InvoiceResponse, we fetch them separately
      try {
        const payData = await apiClient<Payment[]>(`/payments?invoice_id=${id}`);
        // Filter by invoice ID if the endpoint returns all payments
        const relatedPayments = payData.filter(p => p.id !== undefined); 
        setPayments(relatedPayments);
      } catch (e) {
        // Fallback if backend nested it
        if (invData.payments) setPayments(invData.payments);
      }
      
    } catch (error) {
      console.error(error);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, [id]);

  const handlePost = async () => {
    if(!confirm("Post this Invoice? This locks the document and allows payments.")) return;
    try {
      await apiClient(`/invoices/${id}/post`, { method: "POST" });
      fetchData();
    } catch (err: any) {
      alert(err.message || "Failed to post invoice");
    }
  };

  const handleRecordPayment = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!invoice) return;
    if (!paymentAmount || Number(paymentAmount) <= 0) return alert("Amount must be greater than 0");
    if (Number(paymentAmount) > invoice.amount_due) return alert("Cannot pay more than the amount due");

    setPaymentProcessing(true);
    try {
      // Step 1: Create the Payment (Draft) matching schemas/payment.py
      const paymentPayload = {
        customer_id: invoice.customer_id,
        invoice_id: invoice.id,
        date: new Date().toISOString(),
        amount: Number(paymentAmount),
        payment_method: paymentMethod,
        reference: paymentRef,
      };
      
      const createdPayment = await apiClient<Payment>("/payments", {
        method: "POST",
        body: JSON.stringify(paymentPayload)
      });

      // Step 2: Post the Payment to deduct balance
      await apiClient(`/payments/${createdPayment.id}/post`, {
        method: "POST"
      });

      setShowModal(false);
      setPaymentRef("");
      fetchData(); // Refresh everything
    } catch (err: any) {
      alert(err.message || "Failed to record and post payment");
    } finally {
      setPaymentProcessing(false);
    }
  };

  if (loading) return <div className="p-8">Loading...</div>;
  if (!invoice) return <div className="p-8">Invoice not found</div>;

  const isPaid = invoice.amount_due <= 0 && invoice.grand_total > 0;

  return (
    <PermissionGuard permission="invoice:read">
      <div className="space-y-6 max-w-6xl mx-auto pb-12">
        
        {/* Header Actions */}
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-4">
            <button onClick={() => router.back()} className="p-2 hover:bg-gray-100 rounded-full">
              <ArrowLeft className="h-5 w-5"/>
            </button>
            <div>
              <h1 className="text-2xl font-bold text-gray-900">{invoice.invoice_number}</h1>
              <p className="text-sm text-gray-500">
                Date: {format(new Date(invoice.date), "PPP")}
              </p>
            </div>
          </div>
          
          <div className="flex gap-3 items-center">
            {/* Status Badges */}
            <span className={`px-3 py-1 text-xs font-semibold rounded-full uppercase ${
               invoice.status === InvoiceStatus.POSTED ? "bg-blue-100 text-blue-800" : "bg-gray-100 text-gray-800"
            }`}>
              {invoice.status.replace("_", " ")}
            </span>
            
            <span className={`px-3 py-1 text-xs font-semibold rounded-full uppercase ${
               isPaid ? "bg-green-100 text-green-800" : 
               invoice.amount_paid > 0 ? "bg-yellow-100 text-yellow-800" : "bg-red-100 text-red-800"
            }`}>
              {isPaid ? "PAID" : invoice.amount_paid > 0 ? "PARTIAL" : "UNPAID"}
            </span>

            {/* Action Buttons */}
            {invoice.status === InvoiceStatus.DRAFT && (
              <button onClick={handlePost} className="flex items-center gap-2 bg-blue-600 text-white px-4 py-2 rounded-md hover:bg-blue-700 text-sm font-medium">
                <CheckCircle className="h-4 w-4"/> Post Invoice
              </button>
            )}
            {invoice.status === InvoiceStatus.POSTED && !isPaid && (
              <button onClick={() => setShowModal(true)} className="flex items-center gap-2 bg-green-600 text-white px-4 py-2 rounded-md hover:bg-green-700 text-sm font-medium">
                <DollarSign className="h-4 w-4"/> Record Payment
              </button>
            )}
          </div>
        </div>

        {/* Two Column Layout */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          
          {/* Main Content (Lines) */}
          <div className="lg:col-span-2 space-y-6">
            <div className="bg-white border rounded-xl overflow-hidden shadow-sm">
              <div className="p-6 border-b flex items-center gap-2">
                <Receipt className="h-5 w-5 text-gray-500" />
                <h3 className="text-lg font-medium text-gray-900">Invoice Lines</h3>
              </div>
              <table className="min-w-full divide-y divide-gray-200">
                 <thead className="bg-gray-50">
                   <tr>
                     <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Description</th>
                     <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase">Qty</th>
                     <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase">Price</th>
                     <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase">Total</th>
                   </tr>
                 </thead>
                 <tbody className="bg-white divide-y divide-gray-200">
                   {invoice.lines?.map((line) => (
                     <tr key={line.id}>
                       <td className="px-6 py-4 text-sm font-medium text-gray-900">
                         {line.item_name || line.description || "-"}
                       </td>
                       <td className="px-6 py-4 text-sm text-gray-500 text-right">{line.quantity}</td>
                       <td className="px-6 py-4 text-sm text-gray-500 text-right">${line.unit_price}</td>
                       <td className="px-6 py-4 text-sm text-gray-900 text-right font-medium">${line.total}</td>
                     </tr>
                   ))}
                 </tbody>
              </table>
              <div className="bg-gray-50 p-6 border-t flex flex-col items-end space-y-2">
                 <div className="flex justify-between w-64 text-sm text-gray-600">
                   <span>Subtotal:</span>
                   <span>${invoice.subtotal.toLocaleString()}</span>
                 </div>
                 <div className="flex justify-between w-64 text-sm text-gray-600">
                   <span>Tax:</span>
                   <span>${invoice.tax_total.toLocaleString()}</span>
                 </div>
                 <div className="flex justify-between w-64 text-lg font-bold text-gray-900 pt-2 border-t border-gray-200">
                   <span>Grand Total:</span>
                   <span>${invoice.grand_total.toLocaleString()}</span>
                 </div>
              </div>
            </div>
          </div>

          {/* Sidebar Content (Payment History) */}
          <div className="space-y-6">
            <div className="bg-white border rounded-xl shadow-sm p-6">
              <h3 className="text-sm font-medium text-gray-500 uppercase tracking-wider mb-4">Payment Summary</h3>
              <div className="space-y-4">
                <div className="flex justify-between items-center">
                  <span className="text-gray-600">Amount Paid</span>
                  <span className="font-medium text-green-600">${invoice.amount_paid.toLocaleString()}</span>
                </div>
                <div className="flex justify-between items-center pt-4 border-t border-dashed">
                  <span className="text-gray-900 font-bold">Amount Due</span>
                  <span className="text-2xl font-black text-red-600">${invoice.amount_due.toLocaleString()}</span>
                </div>
              </div>
            </div>

            {payments.length > 0 && (
              <div className="bg-white border rounded-xl shadow-sm p-6">
                <h3 className="text-sm font-medium text-gray-500 uppercase tracking-wider mb-4">Payment History</h3>
                <div className="space-y-4">
                  {payments.map((payment) => (
                    <div key={payment.id} className="flex items-center justify-between text-sm border-b pb-2 last:border-0 last:pb-0">
                      <div>
                        <p className="font-medium text-gray-900">{format(new Date(payment.date), "MMM d, yyyy")}</p>
                        <p className="text-xs text-gray-500">{payment.payment_method} • {payment.reference || "No ref"}</p>
                      </div>
                      <div className="text-right">
                        <div className="font-bold text-gray-900">${payment.amount.toLocaleString()}</div>
                        <div className="text-[10px] uppercase font-bold text-green-600">{payment.status}</div>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Payment Modal */}
      {showModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 backdrop-blur-sm">
          <div className="bg-white rounded-xl shadow-xl w-full max-w-md overflow-hidden">
            <div className="px-6 py-4 border-b flex justify-between items-center">
              <h3 className="text-lg font-bold text-gray-900">Record Payment</h3>
              <button onClick={() => setShowModal(false)} className="text-gray-400 hover:text-gray-600">
                <X className="h-5 w-5" />
              </button>
            </div>
            <form onSubmit={handleRecordPayment} className="p-6 space-y-4">
              <div className="bg-gray-50 p-4 rounded-lg flex justify-between items-center border border-gray-100">
                <span className="text-sm text-gray-600">Outstanding Balance</span>
                <span className="font-bold text-red-600">${invoice.amount_due.toLocaleString()}</span>
              </div>
              
              <div>
                <label className="block text-sm font-medium text-gray-700">Payment Amount ($) *</label>
                <input 
                  type="number" 
                  step="0.01"
                  max={invoice.amount_due}
                  required
                  value={paymentAmount} 
                  onChange={(e) => setPaymentAmount(Number(e.target.value))}
                  className="mt-1 block w-full rounded-md border-gray-300 border p-2 shadow-sm focus:border-blue-500 focus:ring-blue-500" 
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700">Payment Method *</label>
                <select 
                  required
                  value={paymentMethod} 
                  onChange={(e) => setPaymentMethod(e.target.value)}
                  className="mt-1 block w-full rounded-md border-gray-300 border p-2 shadow-sm focus:border-blue-500 focus:ring-blue-500 bg-white" 
                >
                  <option value="BANK">Bank Transfer</option>
                  <option value="CASH">Cash</option>
                  <option value="CREDIT_CARD">Credit Card</option>
                  <option value="CHEQUE">Cheque</option>
                </select>
              </div>
              
              <div>
                <label className="block text-sm font-medium text-gray-700">Reference / Check #</label>
                <input 
                  type="text" 
                  value={paymentRef} 
                  onChange={(e) => setPaymentRef(e.target.value)}
                  placeholder="e.g. TR-99231"
                  className="mt-1 block w-full rounded-md border-gray-300 border p-2 shadow-sm focus:border-blue-500 focus:ring-blue-500" 
                />
              </div>

              <div className="pt-4 flex justify-end gap-2">
                <button type="button" onClick={() => setShowModal(false)} className="px-4 py-2 border rounded-md text-sm font-medium text-gray-700 bg-white hover:bg-gray-50">
                  Cancel
                </button>
                <button type="submit" disabled={paymentProcessing} className="px-4 py-2 border border-transparent rounded-md shadow-sm text-sm font-medium text-white bg-green-600 hover:bg-green-700 focus:outline-none disabled:opacity-50 flex items-center gap-2">
                  {paymentProcessing ? "Processing..." : "Submit & Post Payment"}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </PermissionGuard>
  );
}