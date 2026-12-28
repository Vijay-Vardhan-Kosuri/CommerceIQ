from apps.businesses.pagination import StandardResultsPagination


def test_standard_pagination_limits():
    p = StandardResultsPagination()
    assert p.page_size == 25
    assert p.max_page_size == 200
    assert p.page_size_query_param == "page_size"
