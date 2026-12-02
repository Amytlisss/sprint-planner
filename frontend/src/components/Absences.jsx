import { useState, useEffect } from 'react';
import { getMembers, getAbsences, createAbsence, deleteAbsence } from '../api';

export default function Absences() {
  const [members, setMembers] = useState([]);
  const [absences, setAbsences] = useState([]);
  const [memberId, setMemberId] = useState('');
  const [startDate, setStartDate] = useState('');
  const [endDate, setEndDate] = useState('');
  const [reason, setReason] = useState('Отпуск');
  const [error, setError] = useState('');

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    const membersData = await getMembers();
    setMembers(membersData);
    const absencesData = await getAbsences();
    setAbsences(absencesData);
  };

  // Клиентская валидация перед отправкой на сервер
  const validateForm = () => {
    if (!memberId) {
      setError('Выберите сотрудника');
      return false;
    }
    if (!startDate || !endDate) {
      setError('Укажите обе даты');
      return false;
    }
    if (new Date(endDate) < new Date(startDate)) {
      setError('Дата окончания не может быть раньше даты начала');
      return false;
    }
    setError('');
    return true;
  };

  const resetForm = () => {
    setMemberId('');
    setStartDate('');
    setEndDate('');
    setReason('Отпуск');
    setError('');
  };

  const handleAdd = async () => {
    if (!validateForm()) return;

    await createAbsence({
      member_id: parseInt(memberId),
      start_date: startDate,
      end_date: endDate,
      reason,
    });

    resetForm();
    loadData();
  };

  const handleDelete = async (id) => {
    if (confirm('Удалить запись об отсутствии?')) {
      await deleteAbsence(id);
      loadData();
    }
  };

  // Подсчёт дней отсутствия для отображения в таблице
  const getDaysCount = (start, end) => {
    const msPerDay = 1000 * 60 * 60 * 24;
    const diff = Math.round((new Date(end) - new Date(start)) / msPerDay) + 1;
    return diff > 0 ? diff : 0;
  };

  return (
    <div className="card">
      <h2>Отпуска и праздники</h2>

      <div style={{ display: 'flex', gap: '12px', marginBottom: '24px', flexWrap: 'wrap' }}>
        <div className="form-group" style={{ flex: 1, minWidth: '200px' }}>
          <label>Сотрудник</label>
          <select value={memberId} onChange={(e) => setMemberId(e.target.value)}>
            <option value="">Выберите сотрудника</option>
            {members.map((m) => (
              <option key={m.id} value={m.id}>
                {m.name} ({m.role})
              </option>
            ))}
          </select>
        </div>

        <div className="form-group" style={{ flex: 1, minWidth: '150px' }}>
          <label>Дата начала</label>
          <input
            type="date"
            value={startDate}
            onChange={(e) => setStartDate(e.target.value)}
          />
        </div>

        <div className="form-group" style={{ flex: 1, minWidth: '150px' }}>
          <label>Дата окончания</label>
          <input
            type="date"
            value={endDate}
            onChange={(e) => setEndDate(e.target.value)}
          />
        </div>

        <div className="form-group" style={{ flex: 1, minWidth: '150px' }}>
          <label>Причина</label>
          <select value={reason} onChange={(e) => setReason(e.target.value)}>
            <option value="Отпуск">Отпуск</option>
            <option value="Больничный">Больничный</option>
            <option value="Праздник">Праздник</option>
            <option value="Другое">Другое</option>
          </select>
        </div>

        <button className="btn" onClick={handleAdd} style={{ marginTop: '24px' }}>
          Добавить
        </button>
      </div>

      {error && (
        <div
          style={{
            padding: '12px',
            backgroundColor: '#fdecea',
            color: '#c0392b',
            borderRadius: '6px',
            marginBottom: '16px',
            fontSize: '14px',
          }}
        >
          {error}
        </div>
      )}

      {absences.length === 0 ? (
        <p style={{ color: '#7a7268' }}>Отсутствий пока не добавлено.</p>
      ) : (
        <table className="table">
          <thead>
            <tr>
              <th>Сотрудник</th>
              <th>Начало</th>
              <th>Конец</th>
              <th>Дней</th>
              <th>Причина</th>
              <th>Действия</th>
            </tr>
          </thead>
          <tbody>
            {absences.map((a) => (
              <tr key={a.id}>
                <td>{a.member_name}</td>
                <td>{a.start_date}</td>
                <td>{a.end_date}</td>
                <td>{getDaysCount(a.start_date, a.end_date)}</td>
                <td>{a.reason}</td>
                <td>
                  <button
                    onClick={() => handleDelete(a.id)}
                    style={{
                      color: '#c0392b',
                      background: 'none',
                      border: 'none',
                      cursor: 'pointer',
                    }}
                  >
                    Удалить
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </div>
  );
}