# Database Schema Design

## Core Relational Entities

All domain tables include `id` (UUID or BigAutoField), `created_at`, and `updated_at` timestamps, with foreign key constraints and composite indexes optimized for analytical queries.

### Identity, RBAC & Tenancy
- `businesses`: Tenant organizations (`id`, `name`, `slug`, `currency`, `timezone`, `is_active`).
- `users`: Custom user model (`email` unique, `business_id` FK, `is_active`, `is_email_verified`, `failed_login_attempts`, `locked_until`).
- `roles`: 8 system roles + custom roles (`name`, `slug`, `hierarchy_level`, `is_system_role`).
- `permissions`: Granular permissions (`code` e.g. `sales:view`, `sql:execute`, `ml:train`).
- `user_roles`: M2M assignment of roles to users within a business scope.
- `role_permissions`: M2M mapping of permissions to roles.
- `login_history`: Audit trail of login successes, failures, IP, and user agent.

### E-Commerce Core
- `product_categories`: Hierarchical categories (`business_id`, `name`, `parent_id`).
- `brands`: Product brands (`business_id`, `name`).
- `suppliers`: Inventory suppliers (`business_id`, `name`, `lead_time_days`).
- `products`: Catalog items (`business_id`, `sku`, `name`, `category_id`, `brand_id`, `supplier_id`, `unit_cost`, `unit_price`, `reorder_point`, `is_active`).
- `customers`: Customer profiles (`business_id`, `external_id`, `email`, `full_name`, `acquired_at`, `country`, `region`, `city`).
- `customer_addresses`: Normalized shipping/billing addresses (`customer_id`, `country`, `state`, `city`, `postal_code`).
- `orders`: Sales orders (`business_id`, `order_number`, `customer_id`, `status`, `order_date`, `gross_amount`, `discount_amount`, `tax_amount`, `net_amount`, `region`).
- `order_items`: Line items (`order_id`, `product_id`, `quantity`, `unit_price`, `unit_cost`, `discount_amount`, `line_total`).
- `payments`: Payment transactions (`order_id`, `method`, `status`, `amount`, `paid_at`).
- `refunds`: Monetary refunds (`order_id`, `amount`, `reason`, `refunded_at`).
- `returns`: Physical product returns (`order_item_id`, `quantity`, `reason`, `returned_at`).

### Inventory & Marketing
- `inventory`: Current stock state (`business_id`, `product_id`, `quantity_on_hand`, `quantity_reserved`, `warehouse_location`).
- `inventory_movements`: Ledger of stock changes (`inventory_id`, `movement_type`, `quantity_delta`, `reference`, `moved_at`).
- `marketing_campaigns`: Campaigns (`business_id`, `name`, `channel`, `budget`, `start_date`, `end_date`).
- `campaign_interactions`: Attribution events (`campaign_id`, `customer_id`, `order_id`, `interaction_type`, `occurred_at`).

### Analytics, Segmentation, Forecasting & BI
- `customer_segments`: Segment definitions (`business_id`, `name`, `code`, `r_min..m_max`).
- `customer_segment_assignments`: Snapshot assignments (`business_id`, `customer_id`, `segment_id`, `recency_days`, `frequency_count`, `monetary_value`, `rfm_score`, `computed_at`).
- `forecasting_models`: Model registry (`business_id`, `name`, `algorithm`, `target_type`, `version`, `artifact_path`, `metrics_json`).
- `forecasting_runs`: Execution history (`model_id`, `horizon_days`, `status`, `train_start`, `train_end`, `test_start`, `test_end`, `mae`, `rmse`, `mape`).
- `forecast_results`: Predicted series (`run_id`, `forecast_date`, `predicted_value`, `lower_bound`, `upper_bound`, `actual_value`).
- `datasets` & `data_import_jobs`: Upload tracking, column mapping, validation errors, and rollback metadata.
- `saved_queries` & `query_execution_logs`: SQL workspace persistence and execution audit.
- `reports` & `report_schedules`: BI report definitions, export history, and Celery Beat schedules.
- `notifications`: In-app alerts (`business_id`, `user_id`, `alert_type`, `severity`, `title`, `message`, `is_read`).
- `audit_logs`: Immutable security & operational audit trail (`business_id`, `actor_id`, `action`, `resource_type`, `resource_id`, `metadata_json`, `ip_address`).
