import { productService } from './productService';
import { customerService } from './customerService';
import { orderService } from './orderService';

export const dashboardService = {
  getStats: async () => {
    const [productsRes, customersRes, ordersRes] = await Promise.all([
      productService.getAll(),
      customerService.getAll(),
      orderService.getAll()
    ]);
    
    return {
      totalProducts: productsRes.data.length,
      totalCustomers: customersRes.data.length,
      totalOrders: ordersRes.data.length,
      recentOrders: ordersRes.data.sort((a, b) => new Date(b.order_date) - new Date(a.order_date)).slice(0, 5),
      lowStockProducts: productsRes.data.filter(p => p.stock_quantity < 10),
    };
  }
};
