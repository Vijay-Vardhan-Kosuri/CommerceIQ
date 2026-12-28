def test_product_analytics_query_count_bounded(auth_client, seeded_data, django_assert_max_num_queries):
    with django_assert_max_num_queries(15):
        res = auth_client.get("/api/v1/products/analytics/")
        assert res.status_code == 200
