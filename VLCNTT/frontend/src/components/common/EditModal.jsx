import React, { useState, useEffect } from 'react';
import Modal from './Modal';

const EditModal = ({ isOpen, onClose, field, currentValue, onSave, loading }) => {
  const [value, setValue] = useState(currentValue || '');
  const [error, setError] = useState('');

  useEffect(() => {
    setValue(currentValue || '');
    setError('');
  }, [currentValue, isOpen]);

  const handleSave = () => {
    // Validation
    if (field === 'default_portion') {
      const numValue = parseInt(value);
      if (!numValue || numValue < 1 || numValue > 300) {
        setError('Please enter a valid number between 1 and 300');
        return;
      }
    } else if (!value.trim()) {
      setError('This field cannot be empty');
      return;
    }
    
    setError('');
    onSave(field, value);
  };

  const getFieldLabel = () => {
    switch (field) {
      case 'display_name':
        return 'Display Name';
      case 'default_portion':
        return 'Default Portion';
      default:
        return field.replace('_', ' ');
    }
  };

  return (
    <Modal
      open={isOpen}
      onClose={onClose}
      title={`Edit ${getFieldLabel()}`}
      onConfirm={handleSave}
      onCancel={onClose}
      confirmText="Save"
      cancelText="Cancel"
      confirmButtonColor="bg-green-600 hover:bg-green-500"
      icon="edit"
      loading={loading}
    >
      <div className="space-y-4">
        {error && (
          <div className="bg-red-100 border border-red-400 text-red-700 px-3 py-2 rounded text-sm">
            {error}
          </div>
        )}
        
        {field === 'default_portion' ? (
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Default Portion (seconds)
            </label>
            <input
              type="number"
              min="1"
              max="300"
              value={value}
              onChange={(e) => setValue(e.target.value)}
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-green-500 focus:border-green-500"
              placeholder="Enter seconds (e.g., 30)"
            />
            <p className="text-xs text-gray-500 mt-1">Recommended: 2-5 seconds</p>
          </div>
        ) : (
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Display Name
            </label>
            <input
              type="text"
              value={value}
              onChange={(e) => setValue(e.target.value)}
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-green-500 focus:border-green-500"
              placeholder="Enter your display name"
            />
          </div>
        )}
      </div>
    </Modal>
  );
};

export default EditModal;
