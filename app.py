import streamlit as st
import pandas as pd
import os
import time
from dotenv import load_dotenv
from data.merchants import categorize_merchant, SUBSCRIPTION_SERVICES
from data.statement_detector import parse_and_detect, normalize_transactions
from data.card_rewards import (
    get_reward_rate,
    find_best_card_for_category,
    get_card_recommendations,
    map_detected_to_profile
)

load_dotenv()

st.set_page_config(
    page_title="SpendLens",
    page_icon="🔍",
    layout="centered"
)

# ============== STYLING ==============
st.markdown("""
<style>
    /* Base */
    .block-container { max-width: 720px; padding-top: 1.5rem; padding-bottom: 3rem; }
    .stApp { background-color: #FFFFFF; }

    /* Hide default streamlit elements */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}

    /* Typography */
    h1 { font-size: 1.75rem; font-weight: 600; color: #1F2937; margin-bottom: 0.25rem; }
    h2 { font-size: 1.15rem; font-weight: 500; color: #374151; margin-top: 0; margin-bottom: 0.5rem; }

    /* Hero section */
    .hero-section {
        text-align: center;
        padding: 2rem 0 1.5rem 0;
    }
    .headline-amount {
        font-size: 3rem;
        font-weight: 700;
        color: #111827;
        margin: 0;
        line-height: 1.1;
    }
    .headline-sub {
        font-size: 0.95rem;
        color: #6B7280;
        margin-top: 0.5rem;
    }

    /* Category pills */
    .category-pills {
        display: flex;
        justify-content: center;
        gap: 0.75rem;
        margin-top: 1.5rem;
        flex-wrap: wrap;
    }
    .category-pill {
        background: #F3F4F6;
        border-radius: 12px;
        padding: 0.75rem 1.25rem;
        text-align: center;
        min-width: 90px;
    }
    .pill-icon { font-size: 1.5rem; margin-bottom: 0.25rem; }
    .pill-percent { font-size: 1.1rem; font-weight: 600; color: #111827; }
    .pill-label { font-size: 0.75rem; color: #6B7280; margin-top: 0.1rem; }

    /* Insight cards */
    .insight-card {
        background: #F8FAFC;
        border-radius: 12px;
        padding: 1.25rem 1.5rem;
        margin: 2.5rem 0;
        border: 1px solid #E2E8F0;
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }
    .insight-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(0,0,0,0.05);
    }
    .insight-card-amber {
        background: #FFFBEB;
        border-radius: 12px;
        padding: 1.25rem 1.5rem;
        margin: 2.5rem 0;
        border: 1px solid #FDE68A;
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }
    .insight-card-amber:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(251,191,36,0.15);
    }
    .insight-card-green {
        background: #ECFDF5;
        border-radius: 12px;
        padding: 1.25rem 1.5rem;
        margin: 2.5rem 0;
        border: 1px solid #A7F3D0;
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }
    .insight-card-green:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(16,185,129,0.15);
    }
    .insight-card-blue {
        background: #EFF6FF;
        border-radius: 12px;
        padding: 1.25rem 1.5rem;
        margin: 2.5rem 0;
        border: 1px solid #BFDBFE;
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }
    .insight-card-blue:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(59,130,246,0.15);
    }

    .card-header {
        display: flex;
        align-items: center;
        gap: 0.5rem;
        margin-bottom: 0.75rem;
    }
    .card-icon { font-size: 1.25rem; }
    .card-title { font-size: 0.85rem; font-weight: 600; color: #64748B; text-transform: uppercase; letter-spacing: 0.05em; }
    .card-amount { font-size: 1.5rem; font-weight: 700; color: #111827; margin: 0.25rem 0; }
    .card-body { font-size: 0.9rem; color: #4B5563; line-height: 1.5; }
    .card-detail { font-size: 0.85rem; color: #6B7280; margin-top: 0.5rem; }

    /* Row items */
    .row-item {
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 0.75rem 0;
        border-bottom: 1px solid #F1F5F9;
    }
    .row-item:last-child { border-bottom: none; }
    .row-label { color: #374151; font-size: 0.95rem; }
    .row-value { font-weight: 600; color: #111827; }
    .row-percent { color: #6B7280; font-size: 0.85rem; margin-left: 0.5rem; }

    /* Muted text */
    .muted { color: #6B7280; font-size: 0.9rem; }
    .small-muted { color: #9CA3AF; font-size: 0.8rem; }

    /* File tag */
    .source-tag {
        display: inline-block;
        background: #E0E7FF;
        color: #4338CA;
        padding: 0.25rem 0.75rem;
        border-radius: 6px;
        font-size: 0.8rem;
        font-weight: 500;
    }

    /* Footer */
    .footer {
        text-align: center;
        color: #9CA3AF;
        font-size: 0.75rem;
        margin-top: 3rem;
        padding-top: 1.5rem;
        border-top: 1px solid #E5E7EB;
    }

    /* Upload area */
    .upload-hero {
        text-align: center;
        padding: 3rem 1rem;
    }
    .upload-flow {
        display: flex;
        justify-content: center;
        align-items: center;
        gap: 1rem;
        margin: 1.5rem 0;
        font-size: 1.5rem;
    }
    .upload-flow-arrow { color: #D1D5DB; }
    .upload-subtitle {
        color: #6B7280;
        font-size: 1rem;
        margin-top: 0.5rem;
    }
    .upload-formats {
        color: #9CA3AF;
        font-size: 0.85rem;
        margin-top: 0.25rem;
    }

    /* File list */
    .file-item {
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 0.75rem 0;
        border-bottom: 1px solid #F1F5F9;
        animation: fadeIn 0.3s ease;
    }
    @keyframes fadeIn {
        from { opacity: 0; transform: translateY(-10px); }
        to { opacity: 1; transform: translateY(0); }
    }

    /* Loading animation */
    .loading-container {
        text-align: center;
        padding: 4rem 2rem;
    }
    .loading-spinner {
        width: 48px;
        height: 48px;
        border: 3px solid #E5E7EB;
        border-top-color: #3B82F6;
        border-radius: 50%;
        animation: spin 1s linear infinite;
        margin: 0 auto 1.5rem auto;
    }
    @keyframes spin {
        to { transform: rotate(360deg); }
    }
    .loading-text {
        font-size: 1.1rem;
        color: #374151;
        margin-bottom: 0.5rem;
    }
    .loading-subtext {
        font-size: 0.9rem;
        color: #9CA3AF;
    }

    /* Progress steps */
    .progress-steps {
        display: flex;
        justify-content: center;
        gap: 0.5rem;
        margin-top: 1.5rem;
    }
    .progress-dot {
        width: 8px;
        height: 8px;
        border-radius: 50%;
        background: #E5E7EB;
    }
    .progress-dot.active {
        background: #3B82F6;
        animation: pulse 1s ease infinite;
    }
    .progress-dot.done {
        background: #10B981;
    }
    @keyframes pulse {
        0%, 100% { transform: scale(1); }
        50% { transform: scale(1.3); }
    }

    /* Expand link */
    .expand-link {
        color: #3B82F6;
        font-size: 0.85rem;
        cursor: pointer;
        margin-top: 0.75rem;
        display: inline-block;
    }
    .expand-link:hover {
        text-decoration: underline;
    }

    /* Filter area */
    .filter-section {
        display: flex;
        justify-content: center;
        gap: 1rem;
        margin: 1.5rem 0;
    }
</style>
""", unsafe_allow_html=True)


# ============== CATEGORY ICONS ==============
CATEGORY_ICONS = {
    'food_delivery': '🍕',
    'dining': '🍽️',
    'quick_commerce': '🛒',
    'shopping': '🛍️',
    'travel': '✈️',
    'transport': '🚗',
    'fuel': '⛽',
    'subscription': '📺',
    'entertainment': '🎬',
    'groceries': '🥬',
    'utilities': '💡',
    'telecom': '📱',
    'fitness': '💪',
    'amazon': '📦',
    'flipkart': '📦',
    'other': '📋'
}


# ============== HELPER FUNCTIONS ==============

def categorize_transactions(df):
    df = df.copy()
    df['category'] = df['description'].apply(categorize_merchant)
    return df


def get_month_options(df):
    if df['date'].isna().all():
        return ["Overall"]
    df_valid = df[df['date'].notna()]
    months = df_valid['date'].dt.to_period('M').unique()
    month_strs = sorted([str(m) for m in months])
    formatted = [pd.Period(m).strftime('%b %Y') for m in month_strs]
    return ["Overall"] + formatted


def filter_by_month(df, month_selection):
    if month_selection == "Overall" or df['date'].isna().all():
        return df
    target_period = pd.Period(month_selection, freq='M')
    df_valid = df[df['date'].notna()].copy()
    df_valid['period'] = df_valid['date'].dt.to_period('M')
    return df_valid[df_valid['period'] == target_period].drop(columns=['period'])


def filter_by_source(df, source_selection):
    if source_selection == "All Sources":
        return df
    return df[df['source'] == source_selection]


def calculate_rewards_gap(df, user_cards):
    if not user_cards or len(user_cards) == 0:
        return 0, []
    gaps = []
    total_gap = 0
    for _, row in df.iterrows():
        current_card = row['source']
        category = row['category']
        amount = row['amount']
        current_rate = get_reward_rate(current_card, category)
        best_card, best_rate = find_best_card_for_category(category, user_cards)
        if best_rate > current_rate:
            gap = amount * (best_rate - current_rate) / 100
            total_gap += gap
            if gap > 5:
                gaps.append({
                    'description': row['description'][:35],
                    'amount': amount,
                    'category': category,
                    'used': current_card,
                    'should_use': best_card,
                    'lost': gap
                })
    return total_gap, sorted(gaps, key=lambda x: x['lost'], reverse=True)[:8]


def calculate_insights(df, user_cards):
    total_spend = df['amount'].sum()

    # Category breakdown
    category_breakdown = df.groupby('category')['amount'].agg(['sum', 'count']).reset_index()
    category_breakdown.columns = ['category', 'amount', 'count']
    category_breakdown['percent'] = (category_breakdown['amount'] / total_spend * 100).round(1) if total_spend > 0 else 0
    category_breakdown = category_breakdown.sort_values('amount', ascending=False)
    category_spend = dict(zip(category_breakdown['category'], category_breakdown['amount']))

    # Payment method breakdown
    method_breakdown = df.groupby('source')['amount'].agg(['sum', 'count']).reset_index()
    method_breakdown.columns = ['source', 'amount', 'count']
    method_breakdown['percent'] = (method_breakdown['amount'] / total_spend * 100).round(1) if total_spend > 0 else 0
    method_breakdown = method_breakdown.sort_values('amount', ascending=False)

    # Quick commerce + food delivery fees
    qc_df = df[df['category'] == 'quick_commerce']
    fd_df = df[df['category'] == 'food_delivery']
    qc_total = qc_df['amount'].sum()
    fd_total = fd_df['amount'].sum()
    qc_fees = qc_total * 0.15 / 1.15 if qc_total > 0 else 0
    fd_fees = fd_total * 0.20 / 1.20 if fd_total > 0 else 0
    platform_fees = {
        'quick_commerce_total': qc_total,
        'quick_commerce_fees': qc_fees,
        'quick_commerce_count': len(qc_df),
        'food_delivery_total': fd_total,
        'food_delivery_fees': fd_fees,
        'food_delivery_count': len(fd_df),
        'total_fees': qc_fees + fd_fees
    }

    # Subscriptions
    sub_df = df[df['category'] == 'subscription']
    subscriptions = []
    for _, row in sub_df.iterrows():
        desc = row['description'].lower()
        for service, info in SUBSCRIPTION_SERVICES.items():
            if service in desc:
                subscriptions.append({
                    'name': service.title(),
                    'amount': row['amount'],
                    'category': info['category']
                })
                break
    sub_categories = {}
    sub_overlaps = []
    for sub in subscriptions:
        cat = sub['category']
        if cat in sub_categories:
            sub_overlaps.append(f"{sub_categories[cat]} and {sub['name']}")
        else:
            sub_categories[cat] = sub['name']
    subscription_data = {
        'items': subscriptions,
        'total': sub_df['amount'].sum(),
        'count': len(subscriptions),
        'overlaps': sub_overlaps
    }

    # Micro transactions
    small_txns = df[df['amount'] < 200]
    micro_data = {
        'total': small_txns['amount'].sum(),
        'count': len(small_txns),
        'daily_avg': small_txns['amount'].sum() / 30 if len(small_txns) > 0 else 0
    }

    # Notable transactions
    notable = []
    if len(df) > 0:
        largest = df.loc[df['amount'].idxmax()]
        notable.append({
            'type': 'Largest purchase',
            'description': largest['description'][:40],
            'amount': largest['amount']
        })
    merchant_counts = df.groupby('description').size().sort_values(ascending=False)
    if len(merchant_counts) > 0:
        top_merchant = merchant_counts.index[0]
        top_count = merchant_counts.iloc[0]
        notable.append({
            'type': 'Most frequent',
            'description': f"{top_merchant[:30]} ({top_count}x)",
            'amount': df[df['description'] == top_merchant]['amount'].sum()
        })

    # Rewards gap
    rewards_gap, gap_details = calculate_rewards_gap(df, user_cards)

    # Card recommendations
    recommendations = get_card_recommendations(category_spend, user_cards)

    return {
        'total_spend': total_spend,
        'transaction_count': len(df),
        'category_breakdown': category_breakdown,
        'method_breakdown': method_breakdown,
        'platform_fees': platform_fees,
        'subscriptions': subscription_data,
        'micro_transactions': micro_data,
        'notable': notable,
        'rewards_gap': rewards_gap,
        'rewards_gap_details': gap_details,
        'recommendations': recommendations,
        'category_spend': category_spend
    }


def format_currency(amount):
    if amount >= 100000:
        return f"₹{amount/100000:.2f}L"
    elif amount >= 1000:
        return f"₹{amount:,.0f}"
    else:
        return f"₹{amount:.0f}"


def format_category(cat):
    return cat.replace('_', ' ').title()


def get_category_icon(cat):
    return CATEGORY_ICONS.get(cat, '📋')


# ============== APP FLOW ==============

if 'stage' not in st.session_state:
    st.session_state.stage = 'upload'
if 'files_data' not in st.session_state:
    st.session_state.files_data = []
if 'transactions' not in st.session_state:
    st.session_state.transactions = None
if 'user_cards' not in st.session_state:
    st.session_state.user_cards = []
if 'processing_step' not in st.session_state:
    st.session_state.processing_step = 0


# ============== STAGE 1: UPLOAD ==============
if st.session_state.stage == 'upload':

    st.markdown("""
    <div class='upload-hero'>
        <h1 style='font-size: 2rem; margin-bottom: 0.5rem;'>Where did your money go?</h1>
        <div class='upload-flow'>
            <span>📄</span>
            <span class='upload-flow-arrow'>→</span>
            <span>🔍</span>
            <span class='upload-flow-arrow'>→</span>
            <span>💡</span>
        </div>
        <p class='upload-subtitle'>Drop statements. We read them. You see where your money went.</p>
        <p class='upload-formats'>Credit cards • UPI • Bank exports</p>
    </div>
    """, unsafe_allow_html=True)

    uploaded_files = st.file_uploader(
        "Drop your statements here",
        type=['csv', 'xlsx', 'xls', 'pdf'],
        accept_multiple_files=True,
        label_visibility="collapsed"
    )

    if uploaded_files:
        files_data = []
        total_transactions = 0
        user_cards = []

        # Process files with visual feedback
        file_container = st.container()

        with file_container:
            st.markdown("<div style='margin-top: 1rem;'>", unsafe_allow_html=True)

            for i, file in enumerate(uploaded_files):
                detection, df = parse_and_detect(file)

                if df is not None:
                    normalized = normalize_transactions(df, detection['display_name'])
                    if normalized is not None and len(normalized) > 0:
                        files_data.append({
                            'filename': file.name,
                            'detection': detection,
                            'transactions': normalized
                        })
                        total_transactions += len(normalized)
                        user_cards.append(detection['display_name'])

                        st.markdown(f"""
                        <div class='file-item' style='animation-delay: {i * 0.1}s;'>
                            <div>
                                <span style='color: #10B981; margin-right: 0.5rem;'>✓</span>
                                <strong>{file.name}</strong>
                                <span class='small-muted' style='margin-left: 0.5rem;'>{len(normalized)} transactions</span>
                            </div>
                            <span class='source-tag'>{detection['display_name']}</span>
                        </div>
                        """, unsafe_allow_html=True)

            st.markdown("</div>", unsafe_allow_html=True)

        if files_data:
            st.session_state.files_data = files_data
            st.session_state.user_cards = user_cards

            st.markdown(f"""
            <div style='text-align: center; margin: 1.5rem 0; padding: 1rem; background: #F0FDF4; border-radius: 8px;'>
                <span style='font-size: 1.1rem; font-weight: 600; color: #166534;'>
                    {len(files_data)} files • {total_transactions} transactions ready
                </span>
            </div>
            """, unsafe_allow_html=True)

            if st.button("See Spend Summary →", type="primary", use_container_width=True):
                st.session_state.stage = 'processing'
                st.session_state.processing_step = 0
                st.rerun()
        elif uploaded_files:
            st.warning("Could not parse any transactions from the uploaded files.")


# ============== STAGE 2: PROCESSING ==============
elif st.session_state.stage == 'processing':

    steps = [
        ("Reading statements", "Parsing your transaction data..."),
        ("Categorizing", "Identifying spending categories..."),
        ("Analyzing", "Finding patterns and insights..."),
        ("Preparing", "Building your summary...")
    ]

    current_step = st.session_state.processing_step

    # Progress dots HTML
    dots_html = ""
    for i in range(len(steps)):
        if i < current_step:
            dots_html += "<div class='progress-dot done'></div>"
        elif i == current_step:
            dots_html += "<div class='progress-dot active'></div>"
        else:
            dots_html += "<div class='progress-dot'></div>"

    st.markdown(f"""
    <div class='loading-container'>
        <div class='loading-spinner'></div>
        <div class='loading-text'>{steps[current_step][0]}...</div>
        <div class='loading-subtext'>{steps[current_step][1]}</div>
        <div class='progress-steps'>
            {dots_html}
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Simulate processing steps
    time.sleep(0.5)

    if current_step < len(steps) - 1:
        st.session_state.processing_step += 1
        st.rerun()
    else:
        # Final processing
        all_txns = pd.concat(
            [fd['transactions'] for fd in st.session_state.files_data],
            ignore_index=True
        )
        all_txns = categorize_transactions(all_txns)
        st.session_state.transactions = all_txns
        st.session_state.stage = 'results'
        st.rerun()


# ============== STAGE 3: RESULTS ==============
elif st.session_state.stage == 'results':
    txns = st.session_state.transactions
    user_cards = st.session_state.user_cards

    # Calculate initial insights
    insights = calculate_insights(txns, user_cards)

    # Get date range for display
    if txns['date'].notna().any():
        min_date = txns['date'].min()
        max_date = txns['date'].max()
        period_str = f"{min_date.strftime('%b')} – {max_date.strftime('%b %Y')}"
    else:
        period_str = "All time"

    # ===== HERO SECTION =====
    st.markdown(f"<div class='hero-section'><p class='headline-amount'>{format_currency(insights['total_spend'])}</p><p class='headline-sub'>{period_str} • {insights['transaction_count']} transactions</p></div>", unsafe_allow_html=True)

    # ===== CATEGORY PILLS =====
    top_cats = insights['category_breakdown'].head(4)
    pills_html = "<div class='category-pills'>"
    for _, row in top_cats.iterrows():
        icon = get_category_icon(row['category'])
        pills_html += f"<div class='category-pill'><div class='pill-icon'>{icon}</div><div class='pill-percent'>{row['percent']:.0f}%</div><div class='pill-label'>{format_category(row['category'])}</div></div>"
    pills_html += "</div>"
    st.markdown(pills_html, unsafe_allow_html=True)

    # ===== FILTERS (Below Hero) =====
    st.markdown("<div style='margin: 2rem 0 1rem 0;'>", unsafe_allow_html=True)
    col1, col2 = st.columns(2)
    with col1:
        month_options = get_month_options(txns)
        selected_month = st.selectbox("Time period", month_options, index=0, key="month_filter", label_visibility="collapsed")
    with col2:
        source_options = ["All Sources"] + list(txns['source'].unique())
        selected_source = st.selectbox("Payment source", source_options, index=0, key="source_filter", label_visibility="collapsed")
    st.markdown("</div>", unsafe_allow_html=True)

    # Apply filters and recalculate
    filtered_txns = filter_by_month(txns, selected_month)
    filtered_txns = filter_by_source(filtered_txns, selected_source)

    if len(filtered_txns) > 0:
        insights = calculate_insights(filtered_txns, user_cards)

    # ===== CONVENIENCE TAX CARD =====
    if insights['platform_fees']['total_fees'] > 100:
        st.markdown(f"""
        <div class='insight-card-amber'>
            <div class='card-header'>
                <span class='card-icon'>⚠️</span>
                <span class='card-title'>Convenience Tax</span>
            </div>
            <div class='card-amount'>{format_currency(insights['platform_fees']['total_fees'])}</div>
            <div class='card-body'>
                Estimated platform and delivery fees across Swiggy, Zomato, Blinkit, and Zepto.
            </div>
            <div class='card-detail'>
                Quick commerce: {format_currency(insights['platform_fees']['quick_commerce_total'])} ({insights['platform_fees']['quick_commerce_count']} orders) •
                Food delivery: {format_currency(insights['platform_fees']['food_delivery_total'])} ({insights['platform_fees']['food_delivery_count']} orders)
            </div>
        </div>
        """, unsafe_allow_html=True)

    # ===== REWARDS GAP CARD =====
    if insights['rewards_gap'] > 50:
        st.markdown(f"""
        <div class='insight-card-green'>
            <div class='card-header'>
                <span class='card-icon'>💰</span>
                <span class='card-title'>Rewards Alignment</span>
            </div>
            <div class='card-amount'>{format_currency(insights['rewards_gap'])} potential missed</div>
            <div class='card-body'>
                Some purchases could have earned more rewards on cards you already own.
            </div>
        </div>
        """, unsafe_allow_html=True)

        if insights['rewards_gap_details']:
            with st.expander("Show opportunities →"):
                for gap in insights['rewards_gap_details'][:5]:
                    st.markdown(f"• **{gap['description']}** ({format_currency(gap['amount'])}) — used {gap['used']}, better on {gap['should_use']}")

    # ===== SUBSCRIPTIONS CARD =====
    if insights['subscriptions']['count'] > 0:
        overlap_badge = ""
        if insights['subscriptions']['overlaps']:
            overlap_badge = f"<div style='margin-top: 0.75rem; padding: 0.5rem; background: #FEF3C7; border-radius: 6px; font-size: 0.85rem; color: #92400E;'>⚠️ Overlapping: {', '.join(insights['subscriptions']['overlaps'])}</div>"

        sub_list = ", ".join([s['name'] for s in insights['subscriptions']['items'][:5]])

        st.markdown(f"""
        <div class='insight-card-blue'>
            <div class='card-header'>
                <span class='card-icon'>📺</span>
                <span class='card-title'>Subscriptions</span>
            </div>
            <div class='card-amount'>{format_currency(insights['subscriptions']['total'])}</div>
            <div class='card-body'>
                {insights['subscriptions']['count']} recurring services: {sub_list}
            </div>
            {overlap_badge}
        </div>
        """, unsafe_allow_html=True)

    # ===== MICRO TRANSACTIONS CARD =====
    if insights['micro_transactions']['count'] > 10:
        st.markdown(f"""
        <div class='insight-card'>
            <div class='card-header'>
                <span class='card-icon'>💸</span>
                <span class='card-title'>Small Transactions</span>
            </div>
            <div class='card-amount'>{format_currency(insights['micro_transactions']['total'])}</div>
            <div class='card-body'>
                {insights['micro_transactions']['count']} transactions under ₹200 — averaging {format_currency(insights['micro_transactions']['daily_avg'])}/day
            </div>
        </div>
        """, unsafe_allow_html=True)

    # ===== CARD RECOMMENDATIONS =====
    if insights['recommendations'] and selected_source == "All Sources":
        st.markdown(f"""
        <div class='insight-card-green'>
            <div class='card-header'>
                <span class='card-icon'>💳</span>
                <span class='card-title'>Card Recommendations</span>
            </div>
            <div class='card-body'>
                Based on your spending patterns, these cards may earn you more rewards:
            </div>
        </div>
        """, unsafe_allow_html=True)

        with st.expander("Show recommendations →"):
            for rec in insights['recommendations']:
                st.markdown(f"""
                **{rec['card']}**
                {rec['rate']}% on {format_category(rec['category'])} (you get {rec['current_rate']}% now)
                *Potential savings: {format_currency(rec['monthly_savings'])}/month*
                """)
                st.markdown("---")

    # ===== CATEGORY BREAKDOWN CARD =====
    st.markdown("""
    <div class='insight-card'>
        <div class='card-header'>
            <span class='card-icon'>📊</span>
            <span class='card-title'>Where It Went</span>
        </div>
    </div>
    """, unsafe_allow_html=True)

    for _, row in insights['category_breakdown'].head(7).iterrows():
        icon = get_category_icon(row['category'])
        st.markdown(f"""
        <div class='row-item'>
            <span class='row-label'>{icon} {format_category(row['category'])}</span>
            <span><span class='row-value'>{format_currency(row['amount'])}</span><span class='row-percent'>{row['percent']}%</span></span>
        </div>
        """, unsafe_allow_html=True)

    # ===== PAYMENT METHOD CARD =====
    if selected_source == "All Sources" and len(insights['method_breakdown']) > 1:
        st.markdown("""
        <div class='insight-card' style='margin-top: 2rem;'>
            <div class='card-header'>
                <span class='card-icon'>💳</span>
                <span class='card-title'>How You Paid</span>
            </div>
        </div>
        """, unsafe_allow_html=True)

        for _, row in insights['method_breakdown'].iterrows():
            st.markdown(f"""
            <div class='row-item'>
                <span class='row-label'>{row['source']}</span>
                <span><span class='row-value'>{format_currency(row['amount'])}</span><span class='row-percent'>{row['percent']}%</span></span>
            </div>
            """, unsafe_allow_html=True)

    # ===== NOTABLE TRANSACTIONS =====
    if insights['notable']:
        st.markdown("""
        <div class='insight-card' style='margin-top: 2rem;'>
            <div class='card-header'>
                <span class='card-icon'>⭐</span>
                <span class='card-title'>Notable</span>
            </div>
        </div>
        """, unsafe_allow_html=True)

        for item in insights['notable']:
            st.markdown(f"""
            <div class='row-item'>
                <span class='row-label'>{item['type']}: {item['description']}</span>
                <span class='row-value'>{format_currency(item['amount'])}</span>
            </div>
            """, unsafe_allow_html=True)

    # ===== FOOTER =====
    st.markdown("""
    <div class='footer'>
        <p style='margin-bottom: 0.5rem;'>All insights are based on uploaded statements and are retrospective in nature.</p>
        <p style='margin: 0;'>Built in a hurry, by Shantanu 😉</p>
    </div>
    """, unsafe_allow_html=True)

    # Reset button
    st.markdown("<br>", unsafe_allow_html=True)
    if st.button("← Analyze different statements"):
        st.session_state.stage = 'upload'
        st.session_state.files_data = []
        st.session_state.transactions = None
        st.session_state.user_cards = []
        st.session_state.processing_step = 0
        st.rerun()
