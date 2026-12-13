import streamlit as st
import plotly.graph_objects as go


def format_score(value):

    if value is None:
        return "Unavailable"

    return f"{float(value):.2f}"


def render_feature_chart(features, title, color):

    if not features:
        st.info("No supporting features available.")
        return

    names = [
        str(item.get("feature", "Unknown"))
        for item in features
    ]

    values = [
        float(item.get("contribution", 0))
        for item in features
    ]

    fig = go.Figure(go.Bar(
        x=values,
        y=names,
        orientation="h",
        marker_color=color,
        text=[f"{v:+.4f}" for v in values],
        textposition="auto"
    ))

    fig.update_layout(
        title=title,
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=max(250, len(names) * 35 + 100),
        xaxis_title="Signed Model Contribution",
        yaxis=dict(autorange="reversed"),
        margin=dict(l=20, r=20, t=60, b=40)
    )

    st.plotly_chart(
        fig,
        width="stretch",
        config={"displayModeBar": False}
    )

    st.dataframe(
        [
            {
                "Feature": str(item.get("feature", "")),
                "Contribution": item.get("contribution"),
                "Direction": item.get("direction", "")
            }
            for item in features
        ],
        hide_index=True,
        width="stretch"
    )


def render_text_evidence(result):

    st.markdown("### Machine Learning Evidence")

    data = result.get("text_explanation") or {}

    if not data or data.get("status") != "completed":

        st.info(
            "Text model evidence is unavailable "
            "for this input."
        )

        if data.get("explanation"):
            st.text(str(data["explanation"]))

        return

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Model",
        data.get("model", "Linear SVM")
    )

    col2.metric(
        "Classification",
        data.get("classification", "Unavailable")
    )

    col3.metric(
        "Decision Margin",
        format_score(data.get("decision_margin"))
    )

    if data.get("explanation"):
        st.text(str(data["explanation"]))

    st.markdown("#### Spam-Supporting Features")

    render_feature_chart(
        data.get("spam_supporting_features", []),
        "Spam Feature Contributions",
        "#EF4444"
    )

    st.markdown("#### Ham-Supporting Features")

    render_feature_chart(
        data.get("ham_supporting_features", []),
        "Ham Feature Contributions",
        "#22C55E"
    )

    st.caption(
        "Feature contributions explain the model decision. "
        "They are not fraud probabilities or causal proof."
    )


def render_url_evidence(result):

    st.markdown("### URL Risk Evidence")

    urls = result.get("url_explanations") or []

    if not urls:

        st.info("No URL evidence available.")
        return

    for index, item in enumerate(urls, start=1):

        with st.container(border=True):

            st.markdown(f"#### URL Analysis {index}")

            st.caption("Analyzed Domain")

            st.text(
                str(item.get("domain", "Unavailable"))
            )

            if "combined_url_score" not in item:

                st.warning("URL risk score unavailable.")

                if item.get("explanation"):
                    st.text(str(item["explanation"]))

                continue

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "ML URL Risk Score",
                format_score(item.get("ml_phishing_score"))
            )

            col2.metric(
                "URL Rule-Based Risk Score",
                format_score(item.get("rule_based_score"))
            )

            col3.metric(
                "URL-Specific Risk Score",
                format_score(item.get("combined_url_score"))
            )

            st.text(
                str(item.get("classification", "Unavailable"))
            )

            score = item.get("combined_url_score")

            if score is not None and score >= 60:

                st.error(
                    "Elevated URL risk indicator. "
                    "Independent verification is recommended."
                )

            st.markdown("#### Detected Warning Indicators")

            indicators = item.get("warning_indicators") or []

            if indicators:

                for indicator in indicators:
                    st.text(str(indicator))

            else:

                st.info(
                    "No structural warning indicators reported. "
                    "This does not guarantee URL safety."
                )

            if item.get("explanation"):
                st.text(str(item["explanation"]))

    st.caption(
        "URL analysis is structural and offline. "
        "No website was visited or verified."
    )


def render_rule_evidence(result):

    st.markdown("### Rule-Based Detection Evidence")

    rules = result.get("rule_explanations") or []

    if not rules:

        st.info("No matching risk rules reported.")

    else:

        for item in rules:

            with st.container(border=True):

                left, right = st.columns([4, 1])

                with left:

                    st.text(
                        str(item.get("rule", "Risk Rule"))
                    )

                    st.text(
                        str(item.get("reason", ""))
                    )

                    evidence = item.get("matched_evidence")

                    if evidence:

                        st.caption("Matched Evidence")

                        if isinstance(evidence, list):

                            for value in evidence:
                                st.text(str(value))

                        else:

                            st.text(str(evidence))

                with right:

                    st.metric(
                        "Rule Points",
                        item.get("rule_points", 0)
                    )

    removed = result.get("negated_requests_removed")

    if removed:

        with st.expander("Negated Request Handling"):

            st.info(
                "Explicitly negated credential requests "
                "were handled separately by the risk engine."
            )

            st.text(str(removed))

    st.caption(
        "Rule points represent predefined heuristic indicators. "
        "They do not independently establish fraud."
    )


def render_limitations(result):

    st.markdown("### AI Transparency and Limitations")

    st.warning(
        "This application is a research prototype, "
        "not a production fraud prevention system."
    )

    limitations = result.get("limitations") or []

    if isinstance(limitations, str):
        limitations = [limitations]

    for limitation in limitations:
        st.text(str(limitation))

    st.markdown("#### System Safety Status")

    col1, col2 = st.columns(2)

    with col1:

        st.metric("Calibrated Probability", "NO")
        st.metric("Website Visited", "NO")
        st.metric("Safety Verified", "NO")

    with col2:

        st.metric("Automatic Blocking", "DISABLED")
        st.metric("Production Ready", "NO")
        st.metric("Input Saved to Disk", "NO")

    st.caption(
        "The SMS model detects spam-related patterns. "
        "Real-world fraud detection accuracy has not "
        "been independently established."
    )


def render_explanation(result):

    st.divider()

    st.subheader("Explainable AI Analysis")

    st.caption(
        "Understand the evidence behind the AI risk assessment."
    )

    text_tab, url_tab, rule_tab, limit_tab = st.tabs([
        "Text Evidence",
        "URL Evidence",
        "Rule Evidence",
        "Limitations"
    ])

    with text_tab:
        render_text_evidence(result)

    with url_tab:
        render_url_evidence(result)

    with rule_tab:
        render_rule_evidence(result)

    with limit_tab:
        render_limitations(result)
