import { useState } from 'react';
import { useAction } from '../../hooks/useAsync';
import { attendanceService } from '../../services/attendance';

/**
 * Manual attendance entry (HR roles). The server saves it as a manual entry
 * attributed to the HR user and records it in the audit trail.
 */
export function useManualEntry({ directory, setData, toast }) {
  const [manualOpen, setManualOpen] = useState(false);
  const [manual, setManual] = useState({
    employee: '', date: new Date().toISOString().slice(0, 10), checkIn: '08:30', checkOut: '17:30', note: '',
  });
  const manualAction = useAction((payload) => attendanceService.recordManual(payload));

  const submitManual = async () => {
    if (!manual.employee) return toast.warning('Select the employee whose attendance you are adding.');
    const [h1, m1] = manual.checkIn.split(':').map(Number);
    const [h2, m2] = manual.checkOut.split(':').map(Number);
    const hours = Math.max(0, Number(((h2 * 60 + m2 - (h1 * 60 + m1)) / 60).toFixed(1)));
    const person = (directory || []).find((e) => e.id === manual.employee);
    await manualAction.run({ ...manual, hours });
    // Shown immediately; the stored record replaces it on the next reload.
    setData((prev) => ({
      ...prev,
      records: [
        {
          id: `manual-${Date.now()}`,
          employeeId: person?.employeeId || 'MANUAL',
          name: person?.name || 'Unknown',
          department: person?.department || '—',
          date: manual.date,
          checkIn: manual.checkIn,
          checkOut: manual.checkOut,
          hours,
          status: hours > 0 ? 'Present' : 'Absent',
          note: manual.note,
        },
        ...prev.records,
      ],
    }));
    toast.success(
      `Manual attendance for ${person?.name || 'the employee'} was added and flagged for review.`,
      'Entry recorded',
    );
    setManualOpen(false);
    setManual({ ...manual, employee: '', note: '' });
  };

  return { manualOpen, setManualOpen, manual, setManual, pending: !!manualAction.pending, submitManual };
}
