import streamlit as st
import plotly.graph_objects as go


RISK_COLORS = {
    "LOW DETECTED RISK": "#22C55E",
    "SUSPICIOUS": "#F59E0B",
    "HIGH RISK": "#F97316",
    "CRITICAL RISK": "#EF4444",
    "INSUFFICIENT EVIDENCE": "#94A3B8"
}


def render_risk_gauge(result):

    score = result["final_risk_score"]
    level = result["risk_level"]
    color = RISK_COLORS.get(level, "#94A3B8")

    st.subheader("Final Combined Risk Score")

    if score is None:
        st.info("Insufficient evidence to calculate risk.")
        return

    left, right = st.columns([3, 2])

    with left:

        fig = go.Figure(go.Indicator(
            mode="gauge+number",
            value=float(score),

            number={
                "suffix": " / 100",
                "valueformat": ".2f",
                "font": {"size": 36, "color": color}
            },

            title={
                "text": level,
                "font": {"size": 22, "color": color}
            },

            gauge={
                "axis": {
                    "range": [0, 100],
                    "tickvals": [0, 30, 60, 80, 100]
                },

                "bar": {
                    "color": "#F1F5F9",
                    "thickness": 0.20
                },

                "bgcolor": "#111C2E",
                "borderwidth": 0,

                "steps": [
                    {"range": [0, 30], "color": "#22C55E"},
                    {"range": [30, 60], "color": "#F59E0B"},
                    {"range": [60, 80], "color": "#F97316"},
                    {"range": [80, 100], "color": "#EF4444"}
                ],

                "threshold": {
                    "line": {
                        "color": "#FFFFFF",
                        "width": 4
                    },
                    "thickness": 0.8,
                    "value": float(score)
                }
            }
        ))

        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            height=350,
            margin=dict(l=35, r=35, t=80, b=25)
        )

        st.plotly_chart(
            fig,
            width="stretch",
            config={"displayModeBar": False}
        )

    with right:

        with st.container(border=True):

            st.markdown("### Overall Risk Classification")
            st.metric("Final Combined Risk Score", f"{score:.2f}/100")

            if level in ["HIGH RISK", "CRITICAL RISK"]:
                st.error(level)
            elif level == "SUSPICIOUS":
                st.warning(level)
            else:
                st.info(level)

            st.markdown("#### Risk Thresholds")

            st.write("🟢 0–29.99: Low detected risk")
            st.write("🟡 30–59.99: Suspicious")
            st.write("🟠 60–79.99: High risk")
            st.write("🔴 80–100: Critical risk")

    st.caption(
        "Heuristic risk index, not a calibrated fraud probability. "
        "Low detected risk does not guarantee safety."
    )


def render_component_risk(result):

    st.subheader("Individual Component Risk Scores")

    components = result.get("component_contributions", [])

    if not components:
        st.info("No component scores available.")
        return

    names = [
        item["component"] for item in components
    ]

    scores = [
        item["component_score"] for item in components
    ]

    weights = [
        item["effective_weight_percent"] for item in components
    ]

    contributions = [
        item["risk_contribution"] for item in components
    ]

    colors = [
        "#EF4444" if s >= 80
        else "#F97316" if s >= 60
        else "#F59E0B" if s >= 30
        else "#22C55E"
        for s in scores
    ]

    fig = go.Figure(go.Bar(
        x=scores,
        y=names,
        orientation="h",
        marker_color=colors,
        text=[f"{s:.2f}" for s in scores],
        textposition="auto",
        customdata=list(zip(weights, contributions)),
        hovertemplate=(
            "%{y}<br>"
            "Risk Score: %{x:.2f}<br>"
            "Weight: %{customdata[0]:.2f}%<br>"
            "Contribution: %{customdata[1]:.2f}"
            "<extra></extra>"
        )
    ))

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=300,
        xaxis=dict(
            title="Component Risk Score",
            range=[0, 100]
        ),
        yaxis=dict(autorange="reversed"),
        margin=dict(l=15, r=20, t=25, b=40)
    )

    st.plotly_chart(fig, width="stretch")

    st.dataframe(
        [
            {
                "AI Component": name,
                "Component Risk Score": round(score, 2),
                "Weight (%)": round(weight, 2),
                "Contribution": round(contribution, 2)
            }
            for name, score, weight, contribution
            in zip(names, scores, weights, contributions)
        ],
        hide_index=True,
        width="stretch"
    )

    st.caption(
        "Missing components are not treated as zero risk."
    )


def render_priority_adjustments(result):

    st.subheader("Combined Risk Score Adjustment")

    base = result.get("base_risk_score")
    final = result.get("final_risk_score")

    if base is None or final is None:
        st.info("Risk adjustment data unavailable.")
        return

    col1, col2, col3 = st.columns(3)

    col1.metric("Base Combined Risk Score", f"{base:.2f}")
    col2.metric("Priority Adjustment", f"{final-base:+.2f}")
    col3.metric("Final Combined Risk Score", f"{final:.2f}")

    adjustments = result.get("priority_adjustments", [])

    if adjustments:

        for item in adjustments:

            st.warning(
                f"{item['reason']}: "
                f"{item['previous_score']:.2f} → "
                f"{item['adjusted_score']:.2f}"
            )

    else:

        st.info("No priority-based adjustment applied.")

    st.caption(
        "Priority adjustments are predefined heuristic rules."
    )
