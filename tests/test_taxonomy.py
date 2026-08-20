from signal_agent.taxonomy import match_keyword


def test_matches_customer_support():
    assert match_keyword("Customer Support Specialist") == "customer support"


def test_matches_help_desk_case_insensitive():
    assert match_keyword("HELPDESK Technician") == "helpdesk"


def test_matches_short_acronym_with_word_boundary():
    assert match_keyword("CSM - Enterprise") == "csm"
    assert match_keyword("Cosmetics Buyer") is None


def test_no_match_returns_none():
    assert match_keyword("Senior Backend Engineer") is None


def test_empty_text_returns_none():
    assert match_keyword("") is None
