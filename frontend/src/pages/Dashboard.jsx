import React, { useState, useEffect } from 'react';
import { dashboardService } from '../services/dashboardService';
import PageHeader from '../components/common/PageHeader';
import StatCard from '../components/common/StatCard';
import LoadingSpinner from '../components/common/LoadingSpinner';
import DataTable from '../components/common/DataTable';
import ErrorAlert from '../components/common/ErrorAlert';

const Dashboard = () => {
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    const fetchStats = async () => {
      try {
        const data = await dashboardService.getStats();
        setStats(data);
      } catch (error) {
        console.error("Error fetching stats", error);
        setError('Failed to load dashboard statistics. Please ensure the backend is running.');
      } finally {
        setLoading(false);
      }
    };
    fetchStats();
  }, []);

  if (loading) return <LoadingSpinner message="Loading dashboard..." />;
  
  if (error || !stats) {
    return (
      <div>
        <PageHeader title="Dashboard Overview" />
        <ErrorAlert message={error || 'Dashboard data is unavailable.'} />
      </div>
    );
  }

  const orderColumns = [
    { key: 'id', label: 'Order ID' },
    { key: 'total_amount', label: 'Total', render: (val) => `$${val}` },
    { key: 'order_date', label: 'Date', render: (val) => new Date(val).toLocaleDateString() },
  ];

  const stockColumns = [
    { key: 'name', label: 'Product' },
    { key: 'sku', label: 'SKU' },
    { key: 'stock_quantity', label: 'Stock', render: (val) => <span style={{ color: 'red', fontWeight: 'bold' }}>{val}</span> },
  ];

  return (
    <div>
      <PageHeader title="Dashboard Overview" />
      
      <div className="stat-grid">
        <StatCard title="Total Products" value={stats.totalProducts} color="blue" />
        <StatCard title="Total Customers" value={stats.totalCustomers} color="green" />
        <StatCard title="Total Orders" value={stats.totalOrders} color="orange" />
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '2rem', marginTop: '2rem' }}>
        <div className="card">
          <h3>Recent Orders</h3>
          <DataTable columns={orderColumns} data={stats.recentOrders} />
        </div>
        
        <div className="card">
          <h3>Low Stock Alert</h3>
          <DataTable columns={stockColumns} data={stats.lowStockProducts} />
        </div>
      </div>
    </div>
  );
};

export default Dashboard;
