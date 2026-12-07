"""An empty KCI window is an answer, not a failure (7 December 2026).

For a window with no records KCI sends an OAI-PMH noRecordsMatch error whose
root element is declared with xmlns="" while its children carry the OAI-PMH
namespace. The root test then failed and the tool reported PARSE_ERROR, "the
query was not answered; this is not an empty result", for what is exactly an
empty result (ledger, 4 Dec 2026: ARTI, 2015-12-01..2015-12-31).
"""
from __future__ import annotations

from korea_scholarship_mcp import server as S

# KCI's response of 7 Dec 2026, verbatim but for the dates.
KCI_EMPTY = '''<?xml version="1.0" encoding="UTF-8" standalone="no"?>
<OAI-PMH xmlns="" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:schemaLocation="http://www.openarchives.org/OAI/2.0/ http://www.openarchives.org/OAI/2.0/OAI-PMH.xsd">
    <responseDate xmlns="http://www.openarchives.org/OAI/2.0/">2026-12-07T10:53:30Z</responseDate>
    <request from="2015-12-01" metadataPrefix="oai_dc" set="ARTI" until="2015-12-31" verb="ListRecords" xmlns="http://www.openarchives.org/OAI/2.0/">http://open.kci.go.kr/oai/request</request>
    <error code="noRecordsMatch" xmlns="http://www.openarchives.org/OAI/2.0/">The combination of the values of arguments results in an empty set</error>
</OAI-PMH>'''


def _diag(xml: str):
    root, err = S._parse(xml)
    assert err is None
    return S._oai_error(root)


def test_kci_empty_window_is_no_records_not_a_parse_error():
    d = _diag(KCI_EMPTY)
    assert d["code"] == "OAI_NO_RECORDS" and d["level"] == "info"


def test_other_oai_errors_on_an_unnamespaced_root_are_read():
    d = _diag(KCI_EMPTY.replace('code="noRecordsMatch"', 'code="badArgument"'))
    assert d["code"] == "OAI_ERROR" and d["message"].startswith("badArgument")


def test_an_unnamespaced_root_without_oai_children_is_still_not_the_protocol():
    # Something else calling its root OAI-PMH: no child in the OAI-PMH namespace.
    for xml in ('<OAI-PMH><error code="noRecordsMatch">x</error></OAI-PMH>',
                '<OAI-PMH><p>maintenance</p></OAI-PMH>',
                '<html><body>down</body></html>'):
        d = _diag(xml)
        assert d["code"] == "PARSE_ERROR", xml
