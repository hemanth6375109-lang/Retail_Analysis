import React, { useState } from 'react';

function PredictionForm({ onFormSubmit, isLoading }) {
  const [formData, setFormData] = useState({
    region: 'South',
    category: 'Groceries',
    subcategory: 'Household',
    discount: 0,
    target_date: ''
  });

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData({
      ...formData,
      [name]: name === 'discount' ? Number(value) : value
    });
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    onFormSubmit(formData);
  };

  return (
    <div className="form-container">
      <h2>Sales Predictor</h2>
      <form onSubmit={handleSubmit}>
        <div className="form-group">
          <label>Region:</label>
          <select name="region" value={formData.region} onChange={handleChange} required>
            <option value="North">North</option>
            <option value="South">South</option>
            <option value="East">East</option>
            <option value="West">West</option>
          </select>
        </div>

        <div className="form-group">
          <label>Category:</label>
          <input type="text" name="category" value={formData.category} onChange={handleChange} required placeholder="e.g., Groceries" />
        </div>

        <div className="form-group">
          <label>Subcategory:</label>
          <input type="text" name="subcategory" value={formData.subcategory} onChange={handleChange} required placeholder="e.g., Household" />
        </div>

        <div className="form-group">
          <label>Discount Percentage (%):</label>
          <input type="number" name="discount" value={formData.discount} onChange={handleChange} min="0" max="100" required />
        </div>

        <div className="form-group">
          <label>Target Date:</label>
          <input type="date" name="target_date" value={formData.target_date} onChange={handleChange} required min="2023-04-14" />
        </div>

        <button type="submit" disabled={isLoading}>
          {isLoading ? 'Predicting...' : 'Get Prediction'}
        </button>
      </form>
    </div>
  );
}

export default PredictionForm;