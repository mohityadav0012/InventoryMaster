import React, { useState, useEffect } from 'react';
import { orderService } from '../services/orderService';
import { productService } from '../services/productService';
import { customerService } from '../services/customerService';
import PageHeader from '../components/common/PageHeader';
import DataTable from '../components/common/DataTable';
import ErrorAlert from '../components/common/ErrorAlert';
import LoadingSpinner from '../components/common/LoadingSpinner';

const Orders = () => {
  const [orders, setOrders] = useState([]);
  const [products, setProducts] = useState([]);
  const [customers, setCustomers] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [showForm, setShowForm] = useState(false);
  
  const [customerId, setCustomerId] = useState('');
  const [orderItems, setOrderItems] = useState([{ product_id: '', quantity: 1 }]);

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    setLoading(true);
    try {
      const [ordersRes, productsRes, customersRes] = await Promise.all([
        orderService.getAll(),
        productService.getAll(),
        customerService.getAll()
      ]);
      setOrders(ordersRes.data.sort((a, b) => new Date(b.order_date) - new Date(a.order_date)));
      setProducts(productsRes.data);
      setCustomers(customersRes.data);
    } catch (err) {
      setError('Failed to fetch data');
    } finally {
      setLoading(false);
    }
  };

  const handleAddItem = () => {
    setOrderItems([...orderItems, { product_id: '', quantity: 1 }]);
  };

  const handleItemChange = (index, field, value) => {
    const newItems = [...orderItems];
    newItems[index][field] = value;
    setOrderItems(newItems);
  };

  const handleRemoveItem = (index) => {
    setOrderItems(orderItems.filter((_, i) => i !== index));
  };

  const calculateLiveTotal = () => {
    return orderItems.reduce((acc, item) => {
      const product = products.find(p => p.id === item.product_id);
      if (product) return acc + (parseFloat(product.price) * item.quantity);
      return acc;
    }, 0).toFixed(2);
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    
    try {
      await orderService.create({
        customer_id: customerId,
        items: orderItems
      });
      setCustomerId('');
      setOrderItems([{ product_id: '', quantity: 1 }]);
      setShowForm(false);
      fetchData();
      alert('Order placed successfully!');
    } catch (err) {
      setError(err.response?.data?.detail || 'Order creation failed');
    }
  };

  const columns = [
    { key: 'id', label: 'Order ID' },
    { key: 'customer_id', label: 'Customer ID' },
    { key: 'total_amount', label: 'Total', render: (val) => <strong>${val}</strong> },
    { key: 'order_date', label: 'Date', render: (val) => new Date(val).toLocaleString() },
    { key: 'items', label: 'Items', render: (val) => val.length },
  ];

  if (loading && orders.length === 0) return <LoadingSpinner message="Syncing orders..." />;

  return (
    <div>
      <PageHeader 
        title="Orders" 
        actions={
          <button className="btn btn-primary" onClick={() => setShowForm(!showForm)}>
            {showForm ? 'Back to List' : 'Create New Order'}
          </button>
        }
      />

      <ErrorAlert message={error} onClose={() => setError('')} />

      {showForm ? (
        <div className="card">
          <h3>New Order Builder</h3>
          <form onSubmit={handleSubmit}>
            <div className="form-group">
              <label>Select Customer</label>
              <select value={customerId} onChange={(e) => setCustomerId(e.target.value)} required>
                <option value="">-- Choose Customer --</option>
                {customers.map(c => <option key={c.id} value={c.id}>{c.name} ({c.email})</option>)}
              </select>
            </div>

            <div style={{ marginTop: '2rem' }}>
              <h4>Order Items</h4>
              {orderItems.map((item, index) => {
                const selectedProd = products.find(p => p.id === item.product_id);
                return (
                  <div key={index} className="card" style={{ display: 'flex', gap: '1rem', alignItems: 'flex-end', backgroundColor: '#f9fafb' }}>
                    <div className="form-group" style={{ flex: 3 }}>
                      <label>Product</label>
                      <select 
                        value={item.product_id} 
                        onChange={(e) => handleItemChange(index, 'product_id', e.target.value)}
                        required
                      >
                        <option value="">-- Select Product --</option>
                        {products.map(p => (
                          <option key={p.id} value={p.id} disabled={p.stock_quantity === 0}>
                            {p.name} (Price: ${p.price} | Stock: {p.stock_quantity})
                          </option>
                        ))}
                      </select>
                    </div>
                    <div className="form-group" style={{ flex: 1 }}>
                      <label>Qty</label>
                      <input 
                        type="number" 
                        min="1" 
                        value={item.quantity} 
                        onChange={(e) => handleItemChange(index, 'quantity', parseInt(e.target.value) || 0)}
                        required
                      />
                    </div>
                    <div style={{ paddingBottom: '1.25rem' }}>
                      <button type="button" className="btn btn-danger" onClick={() => handleRemoveItem(index)} disabled={orderItems.length === 1}>
                        &times;
                      </button>
                    </div>
                  </div>
                );
              })}
              
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginTop: '1rem' }}>
                <button type="button" className="btn btn-secondary" onClick={handleAddItem}>+ Add Another Item</button>
                <div style={{ fontSize: '1.25rem', fontWeight: 'bold' }}>
                  Estimated Total: ${calculateLiveTotal()}
                </div>
              </div>
            </div>

            <div className="modal-actions" style={{ marginTop: '3rem' }}>
              <button type="button" className="btn btn-secondary" onClick={() => setShowForm(false)}>Cancel</button>
              <button type="submit" className="btn btn-primary" style={{ padding: '0.75rem 2rem' }}>Confirm & Place Order</button>
            </div>
          </form>
        </div>
      ) : (
        <DataTable columns={columns} data={orders} loading={loading} />
      )}
    </div>
  );
};

export default Orders;
