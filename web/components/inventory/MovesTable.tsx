"use client";

import { StockMove, MoveType } from "@/types/inventory";
import { format } from "date-fns";

interface Props {
  moves: StockMove[];
}

export default function MovesTable({ moves }: Props) {
  const getMoveColor = (type: MoveType) => {
    switch (type) {
      case MoveType.INBOUND: return "bg-green-100 text-green-800";
      case MoveType.OUTBOUND: return "bg-blue-100 text-blue-800";
      case MoveType.TRANSFER: return "bg-purple-100 text-purple-800";
      case MoveType.ADJUSTMENT: return "bg-orange-100 text-orange-800";
      default: return "bg-gray-100 text-gray-800";
    }
  };

  return (
    <div className="overflow-hidden shadow ring-1 ring-black ring-opacity-5 sm:rounded-lg">
      <table className="min-w-full divide-y divide-gray-300">
        <thead className="bg-gray-50">
          <tr>
            <th className="py-3.5 pl-4 pr-3 text-left text-sm font-semibold text-gray-900">Reference</th>
            <th className="px-3 py-3.5 text-left text-sm font-semibold text-gray-900">Date</th>
            <th className="px-3 py-3.5 text-center text-sm font-semibold text-gray-900">Type</th>
            <th className="px-3 py-3.5 text-left text-sm font-semibold text-gray-900">Lines Summary</th>
          </tr>
        </thead>
        <tbody className="divide-y divide-gray-200 bg-white">
          {moves.map((move) => (
            <tr key={move.id}>
              <td className="whitespace-nowrap py-4 pl-4 pr-3 text-sm font-medium text-gray-900">{move.reference}</td>
              <td className="whitespace-nowrap px-3 py-4 text-sm text-gray-500">
                {format(new Date(move.date), "MMM d, yyyy")}
              </td>
              <td className="whitespace-nowrap px-3 py-4 text-sm text-center">
                <span className={`inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-medium ${getMoveColor(move.move_type)}`}>
                  {move.move_type.toUpperCase()}
                </span>
              </td>
              <td className="px-3 py-4 text-sm text-gray-500">
                {move.lines.map((line, i) => (
                  <div key={i} className="text-xs">
                    {line.product_name} ({line.quantity}) @ {line.warehouse_name}
                  </div>
                ))}
              </td>
            </tr>
          ))}
          {moves.length === 0 && (
            <tr>
              <td colSpan={4} className="py-8 text-center text-gray-500">No movements recorded.</td>
            </tr>
          )}
        </tbody>
      </table>
    </div>
  );
}