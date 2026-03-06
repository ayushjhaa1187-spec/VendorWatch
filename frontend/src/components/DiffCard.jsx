import React from 'react';
import { format } from 'date-fns';

const DiffCard = ({ diff }) => {
  const formattedDate = diff.timestamp ? format(new Date(diff.timestamp), 'PPpp') : 'Unknown Date';

  return (
    <div className="diff-card" style={{
        border: '1px solid #e0e0e0',
        borderRadius: '8px',
        padding: '16px',
        marginBottom: '16px',
        backgroundColor: '#fff',
        boxShadow: '0 2px 4px rgba(0,0,0,0.05)',
        transition: 'all 0.2s ease-in-out'
    }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '8px' }}>
        <h3 style={{ margin: 0, fontSize: '1.2rem', color: '#111827', fontWeight: 600 }}>{diff.url}</h3>
        <small style={{ color: '#6b7280', fontSize: '0.875rem' }}>{formattedDate}</small>
      </div>

      <p style={{ margin: '8px 0', fontSize: '1rem', color: '#374151', lineHeight: 1.5 }}>
        <strong>Summary:</strong> {diff.summary}
      </p>

      <div className="changes" style={{ marginTop: '12px', borderTop: '1px solid #f3f4f6', paddingTop: '12px' }}>
        {diff.changes && diff.changes.slice(0, 5).map((change, index) => (
          <div key={index} style={{
            color: change.added ? '#065f46' : '#991b1b',
            backgroundColor: change.added ? '#d1fae5' : '#fee2e2',
            padding: '6px 8px',
            margin: '4px 0',
            borderRadius: '4px',
            fontSize: '0.875rem',
            fontFamily: "'Courier New', Courier, monospace",
            overflow: 'hidden',
            textOverflow: 'ellipsis',
            whiteSpace: 'nowrap'
          }}>
            <span style={{ fontWeight: 'bold', marginRight: '8px' }}>{change.added ? '+' : '-'}</span>
            <span>{change.value.substring(0, 150)}{change.value.length > 150 ? '...' : ''}</span>
          </div>
        ))}
        {diff.changes && diff.changes.length > 5 && (
            <div style={{ fontStyle: 'italic', marginTop: '8px', color: '#6b7280', fontSize: '0.875rem' }}>
                ...and {diff.changes.length - 5} more changes
            </div>
        )}
      </div>
    </div>
  );
};

export default DiffCard;
