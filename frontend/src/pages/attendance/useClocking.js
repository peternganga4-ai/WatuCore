import { useEffect, useState } from 'react';
import { useAction } from '../../hooks/useAsync';
import { attendanceService } from '../../services/attendance';

// UTC date: between midnight and 03:00 in Nairobi today's record is not matched.
const todayIso = () => new Date().toISOString().slice(0, 10);

/**
 * The signed-in employee's clock-in state. The server records the authoritative
 * clock times; this only mirrors them so the card shows elapsed time.
 */
export function useClocking({ records, user, setData, toast }) {
  const [clockedIn, setClockedIn] = useState(false);
  const [clockInTime, setClockInTime] = useState(null);
  const clockAction = useAction((payload) => attendanceService.clockIn(payload));
  const clockOutAction = useAction(() => attendanceService.clockOut());

  // Restore the state from today's own record after a reload.
  useEffect(() => {
    const ownRecord = records.find(
      (record) => record.employeeId === user?.employeeId && record.date === todayIso(),
    );
    if (!ownRecord) return;
    if (ownRecord.checkIn && !ownRecord.checkOut) {
      const [hours, minutes] = ownRecord.checkIn.split(':').map(Number);
      const start = new Date();
      start.setHours(hours, minutes, 0, 0);
      setClockInTime(start);
      setClockedIn(true);
    } else if (ownRecord.checkOut) {
      setClockInTime(null);
      setClockedIn(false);
    }
  }, [records, user?.employeeId]);

  const handleClock = async () => {
    const now = new Date();
    if (!clockedIn) {
      // The server stamps the time; the local clock only drives the elapsed counter.
      const result = await clockAction.run();
      if (!result) return;
      setClockInTime(now);
      setClockedIn(true);
      setData(await attendanceService.overview());
      const fallback = `Clocked in at ${now.toTimeString().slice(0, 5)}. Have a productive day.`;
      toast.success(result.message || fallback, 'Clocked in');
    } else {
      const mins = Math.max(1, Math.round((now - clockInTime) / 60000));
      const hours = Number((mins / 60).toFixed(1));
      const result = await clockOutAction.run();
      if (!result) return;
      setClockedIn(false);
      setClockInTime(null);
      setData(await attendanceService.overview());
      const fallback = `Clocked out at ${now.toTimeString().slice(0, 5)} · ${hours}h recorded.`;
      toast.success(result.message || fallback, 'Clocked out');
    }
  };

  const clockElapsed = (() => {
    if (!clockedIn || !clockInTime) return null;
    const mins = Math.max(0, Math.floor((Date.now() - clockInTime.getTime()) / 60000));
    return `${Math.floor(mins / 60)}h ${mins % 60}m`;
  })();

  const pending = !!clockAction.pending || !!clockOutAction.pending;
  return { clockedIn, clockInTime, clockElapsed, pending, handleClock };
}
