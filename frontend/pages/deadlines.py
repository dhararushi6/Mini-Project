from datetime import date
import re
from urllib.request import Request, urlopen

import streamlit as st

from backend.app.services.deadlines import CONSUMER_RULE, NOTICE_RULES
from frontend.services.deadline_candidates import document_dates


def check_source(url):
    try:
        request = Request(url.split('#')[0], method='HEAD', headers={'User-Agent': 'NyayaSetu/1.0'})
        with urlopen(request, timeout=8) as response:
            return response.status
    except (OSError, ValueError):
        return None


def show_deadlines(issue_override=None, facts_override=None, key_prefix='', *,
                   document_pages_override=None, embedded=False):
    if embedded:
        st.subheader('Deadline Guard')
    else:
        st.title('Deadline Guard')
    st.caption('Review a date stated in your document or enter one yourself. This is a reminder, not a legal determination.')
    pages = st.session_state.get('document_pages', []) if document_pages_override is None else document_pages_override
    question = st.text_area('Add details or dates from your legal question (optional)', key=key_prefix + 'deadline_question')
    candidates = document_dates([*pages, {'text': question, 'page_number': None}])
    target_key = key_prefix + 'deadline_date'
    if candidates:
        st.subheader('Dates found in your document')
        st.caption('Select a date only after checking its original line. A receipt or notice date is not necessarily a deadline.')
        for value, page, line in candidates:
            hint = 'Possible deadline wording' if re.search(
                r'\b(deadline|due|last date|before|no later than|respond by|pay by|file by)\b|ಗಡುವು|ಕೊನೆಯ ದಿನ|अंतिम तिथि',
                line, re.IGNORECASE,
            ) else 'Date found'
            st.write(f'{hint}: {value:%d %b %Y} · page {page or "unknown"} · {line}')
        def activity(line):
            text = line.casefold()
            if 'rent' in text and any(word in text for word in ('due', 'pay', 'payment')):
                return 'Pay or check rent'
            if 'delivery' in text or 'delivered' in text:
                return 'Check delivery or contact the seller'
            if 'refund' in text:
                return 'Follow up on refund'
            if any(word in text for word in ('notice', 'respond', 'reply')):
                return 'Review or respond to notice'
            if any(word in text for word in ('deadline', 'due', 'last date', 'before')):
                return 'Review the stated deadline'
            return 'Review this document date'
        choices = list(dict.fromkeys((activity(line), value, page, line) for value, page, line in candidates))
        choice_key = key_prefix + 'document_date_choice'
        def select_document_date():
            st.session_state[target_key] = st.session_state[choice_key][1]
        st.selectbox('Choose an activity to review', choices, index=None, key=choice_key,
                     format_func=lambda item: f'{item[0]} · {item[1]:%d %b %Y} · {item[3][:80]}', on_change=select_document_date)
        st.caption('Suggested activities are based on wording in your document or question. Verify that the date is actually a deadline for the selected action.')
    else:
        st.info('No dates found. Extract a document in Document Intelligence, or enter a date below.')

    selected = st.date_input('Deadline to review', value=None, min_value=date(1900, 1, 1),
                             max_value=date(2100, 12, 31), key=target_key)
    if selected is None:
        st.info('⚪ GREY · No deadline selected')
    else:
        days = (selected - date.today()).days
        if days < 0:
            st.error(f'🔴 Date passed {abs(days)} days ago · {selected:%d %B %Y}')
        elif days <= 30:
            st.error(f'🔴 {days} days remaining · {selected:%d %B %Y}')
        else:
            st.success(f'🟢 {days} days remaining · {selected:%d %B %Y}')
        st.caption('The colour compares this date with today; it does not decide whether a legal deadline applies or whether rights have expired.')

    issue = issue_override or st.session_state.get('issue_type')
    source_url = NOTICE_RULES[issue][5] if issue in NOTICE_RULES else CONSUMER_RULE['url'] if issue == 'Consumer' else None
    if source_url:
        st.subheader('Official source')
        st.link_button('Open the relevant India Code source', source_url)
        if st.button('Check official source online', key=key_prefix + 'check_deadline_source'):
            status = check_source(source_url)
            if status and 200 <= status < 400:
                st.success(f'Official source responded (HTTP {status}). Read the provision and check amendments.')
            else:
                st.warning('The official source could not be reached. Check it again before relying on it.')
        st.caption('A reachable link does not verify that a rule applies to your document or is current.')


def show_deadline_panel(issue_override=None, facts_override=None, key_prefix='', *, document_pages_override=None):
    with st.expander('Deadline Guard · Check possible time limits'):
        issue = issue_override if issue_override is not None else st.session_state.get('issue_type')
        if not issue:
            st.info('Choose an issue type above to use Deadline Guard.')
            return
        show_deadlines(issue, facts_override, key_prefix,
                       document_pages_override=document_pages_override, embedded=True)
