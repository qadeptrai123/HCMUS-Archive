import React from 'react';
import { useFeedingHistory, useDeleteFeedingRecord } from '../api/hooks';
import { useNotification } from '../contexts/NotificationContext';

const mockHistory = [
  { date: '10/07/2025', time: '07:00', type: 'Food', potion: '0.2kg', status: 'Done' },
  { date: '10/07/2025', time: '07:00', type: 'Food', potion: '0.2kg', status: 'Done' },
  { date: '10/07/2025', time: '07:00', type: 'Food', potion: '0.2kg', status: 'Done' },
  { date: '10/07/2025', time: '07:00', type: 'Food', potion: '0.2kg', status: 'Done' },
  { date: '10/07/2025', time: '07:00', type: 'Food', potion: '0.2kg', status: 'Done' },
  { date: '10/07/2025', time: '07:00', type: 'Food', potion: '0.2kg', status: 'Done' },
  { date: '10/07/2025', time: '07:00', type: 'Food', potion: '0.2kg', status: 'Done' },
  { date: '10/07/2025', time: '07:00', type: 'Food', potion: '0.2kg', status: 'Done' },
];

const StatusChip = ({ status }) => (
  <span className={`px-3 py-1 rounded-full text-xs font-semibold ${status === 'Done' ? 'bg-[#22C55E] text-white' : 'bg-gray-300 text-black'}`}>{status}</span>
);

const History = () => {
  const { data: historyData, isLoading, error } = useFeedingHistory();
  const deleteRecordMutation = useDeleteFeedingRecord();
  const { showSuccess, showError } = useNotification();

  // Use real data or fallback to mock data
  const history = historyData || mockHistory;

  const handleDelete = async (id) => {
    try {
      await deleteRecordMutation.mutateAsync(id);
      showSuccess('Record deleted successfully');
    } catch (error) {
      showError('Failed to delete record', 'Please try again');
    }
  };

  if (isLoading) {
    return (
      <div className="min-h-screen bg-[#F3F4F6] pb-4">
        <div className="max-w-md mx-auto pt-4 px-2">
          <h1 className="text-2xl font-bold text-black mb-1">History</h1>
          <p className="text-gray-500 mb-4">Track your pet's feeding and drinking history</p>
          <div className="bg-white rounded-xl shadow p-4">
            <div className="animate-pulse">
              <div className="h-4 bg-gray-200 rounded mb-2"></div>
              <div className="h-4 bg-gray-200 rounded mb-2"></div>
              <div className="h-4 bg-gray-200 rounded"></div>
            </div>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-[#F3F4F6] pb-4">
      <div className="max-w-md mx-auto pt-4 px-2">
        <h1 className="text-2xl font-bold text-black mb-1">History</h1>
        <p className="text-gray-500 mb-4">Track your pet's feeding and drinking history</p>
        <div className="bg-white rounded-xl shadow p-4">
          <div className="overflow-x-auto">
            <table className="min-w-full text-left">
              <thead>
                <tr className="border-b">
                  <th className="py-2 px-2 font-semibold text-gray-700">Date</th>
                  <th className="py-2 px-2 font-semibold text-gray-700">Time</th>
                  <th className="py-2 px-2 font-semibold text-gray-700">Type</th>
                  <th className="py-2 px-2 font-semibold text-gray-700">Potion</th>
                  <th className="py-2 px-2 font-semibold text-gray-700">Status</th>
                </tr>
              </thead>
              <tbody>
                {history.map((entry, index) => (
                  <tr key={index} className="border-b last:border-b-0">
                    <td className="py-2 px-2 text-sm text-gray-600">{entry.date}</td>
                    <td className="py-2 px-2 text-sm text-gray-600">{entry.time}</td>
                    <td className="py-2 px-2 text-sm text-gray-600">{entry.type}</td>
                    <td className="py-2 px-2 text-sm text-gray-600">{entry.potion}</td>
                    <td className="py-2 px-2"><StatusChip status={entry.status} /></td>
                    {entry.id && (
                      <td className="py-2 px-2">
                        <button 
                          onClick={() => handleDelete(entry.id)}
                          className="text-red-500 hover:text-red-700 text-sm"
                          disabled={deleteRecordMutation.isPending}
                        >
                          {deleteRecordMutation.isPending ? 'Deleting...' : 'Delete'}
                        </button>
                      </td>
                    )}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>
  );
};

export default History;
