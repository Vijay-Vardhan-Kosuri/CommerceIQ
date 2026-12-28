def test_dashboard_query_count_bounded(auth_client, seeded_data, django_assert_max_num_queries):
    with django_assert_max_num_queries(20):
        res = auth_client.get("/api/v1/dashboard/summary/")
        assert res.status_code == 200
