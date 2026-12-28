export interface RoleSummary {
  id: number;
  name: string;
  slug: string;
  hierarchy_level: number;
}

export interface UserProfile {
  id: number;
  email: string;
  full_name: string;
  business: number | null;
  business_name: string;
  phone: string;
  job_title: string;
  timezone: string;
  is_active: boolean;
  is_email_verified: boolean;
  roles: RoleSummary[];
  permissions: string[];
}

export interface DashboardResponse {
  filters: {
    start_date: string;
    end_date: string;
    granularity: string;
  };
  kpis: {
    total_revenue: number;
    total_orders: number;
    total_customers: number;
    average_order_value: number;
    total_products: number;
    total_units_sold: number;
    gross_profit: number;
    profit_margin_pct: number;
    customer_retention_rate_pct: number;
    revenue_growth_pct: number;
    sales_growth_pct: number;
  };
  revenue_trend: Array<{ period: string; revenue: number; orders: number }>;
  customer_acquisition_trend: Array<{ period: string; new_customers: number }>;
  top_products: Array<{ product_id: number; name: string; sku: string; units_sold: number; revenue: number }>;
  top_categories: Array<{ category: string; revenue: number; units_sold: number }>;
  regional_sales: Array<{ region: string; revenue: number; orders: number }>;
}
