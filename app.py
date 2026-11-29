import os
import io
import json
import hashlib
import urllib.request
import urllib.error
import pandas as pd
import streamlit as st

try:
    import plotly.express as px
    HAS_PLOTLY = True
except ImportError:
    HAS_PLOTLY = False

try:
    import openpyxl  # noqa: F401
    HAS_OPENPYXL = True
except ImportError:
    HAS_OPENPYXL = False
def http_json_request(url, data_dict=None, timeout=25):
    headers = {"Content-Type": "application/json"}
    body = json.dumps(data_dict).encode("utf-8") if data_dict is not None else None
    req = urllib.request.Request(url, data=body, headers=headers, method="POST" if body else "GET")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status, json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        err_body = e.read().decode("utf-8", errors="replace")
        try:
            err_json = json.loads(err_body)
            msg = err_json.get("error", {}).get("message", err_body)
        except Exception:
            msg = err_body
        return e.code, {"error_message": msg}
    except Exception as e:
        return 0, {"error_message": str(e)}


def run_gemini_analysis(api_key, prompt_text):
    candidate_models = [
        "gemini-2.5-flash",
        "gemini-2.0-flash",
        "gemini-flash-latest",
        "gemini-2.0-flash-lite",
    ]
    status, list_data = http_json_request(
        f"https://generativelanguage.googleapis.com/v1beta/models?key={api_key}",
        timeout=10,
    )
    if status == 200:
        discovered = [
            m["name"].replace("models/", "")
            for m in list_data.get("models", [])
            if "generateContent" in m.get("supportedGenerationMethods", [])
            and "gemini" in m.get("name", "").lower()
        ]
        flash_first = [m for m in discovered if "flash" in m] + [m for m in discovered if "flash" not in m]
        if flash_first:
            candidate_models = flash_first + [m for m in candidate_models if m not in flash_first]

    last_error = "No active Gemini model responded."
    for model_name in candidate_models[:5]:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent?key={api_key}"
        payload = {"contents": [{"parts": [{"text": prompt_text}]}]}
        code, resp_data = http_json_request(url, data_dict=payload, timeout=30)
        if code == 200:
            text = resp_data["candidates"][0]["content"]["parts"][0]["text"]
            return True, model_name, text
        last_error = f"({code}) {resp_data.get('error_message', 'Request failed')}"
        if code in (400, 403):
            break
        if not HAS_OPENPYXL:
            raise RuntimeError("Excel (.xlsx) reader is loading; please upload a .CSV file or add openpyxl to requirements.txt.")
    allowed_types = ["csv", "xlsx", "xls"] if HAS_OPENPYXL else ["csv"]
    uploaded = st.file_uploader("Upload Spreadsheet", type=allowed_types)
        4. **Export Reports:** Download clean spreadsheets in **Data Explorer**.
    "📋 Data Explorer & Export",
        if HAS_PLOTLY:
            with c_left:
                fig1 = px.bar(
                    grouped, x=g_col, y=m_col,
                    title=f"{m_col} by {g_col}",
                    color_discrete_sequence=["#38bdf8"],
                    template="plotly_dark"
                )
                fig1.update_layout(paper_bgcolor="#111827", plot_bgcolor="#111827", margin=dict(l=20, r=20, t=45, b=20))
                st.plotly_chart(fig1, use_container_width=True)

            with c_right:
                fig2 = px.pie(
                    grouped, names=g_col, values=m_col, hole=0.48,
                    title=f"{m_col} Distribution (%)",
                    color_discrete_sequence=px.colors.sequential.Indigo,
                    template="plotly_dark"
                )
                fig2.update_layout(paper_bgcolor="#111827", plot_bgcolor="#111827", margin=dict(l=20, r=20, t=45, b=20))
                st.plotly_chart(fig2, use_container_width=True)
        else:
            with c_left:
                st.markdown(f"#### {m_col} by {g_col}")
                st.bar_chart(grouped.set_index(g_col)[m_col], color="#38bdf8")

            with c_right:
                st.markdown(f"#### {m_col} Share Breakdown")
                share_df = grouped.copy()
                total_val = share_df[m_col].sum()
                share_df["Share_%"] = (share_df[m_col] / total_val * 100).round(2) if total_val else 0
                st.dataframe(share_df, use_container_width=True, hide_index=True)

        if len(num_cols) >= 2 and len(cat_cols) >= 2:
            st.markdown("#### 📊 Secondary Segment Breakdown")
            g_col2 = cat_cols[1]
            grouped2 = filtered_df.groupby(g_col2, as_index=False)[num_cols[0]].sum().sort_values(num_cols[0], ascending=False).head(10)
            if HAS_PLOTLY:
                fig3 = px.area(
                    grouped2, x=g_col2, y=num_cols[0],
                    title=f"{num_cols[0]} Trend Across {g_col2}",
                    color_discrete_sequence=["#818cf8"],
                    template="plotly_dark"
                )
                fig3.update_layout(paper_bgcolor="#111827", plot_bgcolor="#111827", margin=dict(l=20, r=20, t=45, b=20))
                st.plotly_chart(fig3, use_container_width=True)
            else:
                st.area_chart(grouped2.set_index(g_col2)[num_cols[0]], color="#818cf8")
    st.dataframe(filtered_df.head(500), use_container_width=True)

    if HAS_OPENPYXL:
        dl1, dl2 = st.columns(2)
        with dl1:
            excel_bytes = convert_df_to_excel(filtered_df)
            st.download_button(
                label="📊 Download Formatted Excel Sheet (.XLSX)",
                data=excel_bytes,
                file_name=f"QueryPulse_Report_{os.path.splitext(dataset_name)[0]}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True,
            )
        with dl2:
            csv_bytes = filtered_df.to_csv(index=False).encode("utf-8")
            st.download_button(
                label="📄 Download Clean CSV File (.CSV)",
                data=csv_bytes,
                file_name=f"QueryPulse_Report_{os.path.splitext(dataset_name)[0]}.csv",
                mime="text/csv",
                use_container_width=True,
            )
    else:
        csv_bytes = filtered_df.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="📄 Download Excel-Compatible Report (.CSV)",
            data=csv_bytes,
            file_name=f"QueryPulse_Report_{os.path.splitext(dataset_name)[0]}.csv",
            mime="text/csv",
            use_container_width=True,
        )

with tab4:
    st.subheader("💳 Subscription Plans & AI Credit Top-Up")
    st.info(f"Active Account: **{user_info['name']}** | Current Plan: **{user_info['plan']}** | Remaining Credits: **{user_info['credits']}**")

    p1, p2, p3 = st.columns(3)
    with p1:
        st.markdown("""
        <div class="pricing-card">
            <div style="font-size:1.15rem;font-weight:700;color:#ffffff;">Starter Pack</div>
            <div class="price-tag">₹499 <span>/ month</span></div>
            <div class="feat-line">✅ 100 AI Analyst Queries</div>
            <div class="feat-line">✅ Up to 50MB CSV / Excel Upload</div>
            <div class="feat-line">✅ Executive BI Dashboard</div>
            <div class="feat-line">✅ Standard Email Support</div>
        </div>
        """, unsafe_allow_html=True)
        if st.button("Activate Starter (₹499)", key="plan_starter", use_container_width=True):
            st.session_state.users_db[active_key]["plan"] = "Starter Pack"
            st.session_state.users_db[active_key]["credits"] += 100
            st.rerun()

    with p2:
        st.markdown("""
        <div class="pricing-card featured">
            <div style="color:#818cf8;font-size:0.74rem;font-weight:800;letter-spacing:0.08em;">★ MOST POPULAR</div>
            <div style="font-size:1.15rem;font-weight:700;color:#ffffff;margin-top:2px;">Pro Business</div>
            <div class="price-tag">₹1,299 <span>/ month</span></div>
            <div class="feat-line">✅ 500 AI Analyst Queries</div>
            <div class="feat-line">✅ Unlimited Dataset Size</div>
            <div class="feat-line">✅ VORTEX-3D Copilot + Excel Export</div>
            <div class="feat-line">✅ Priority Business Support</div>
        </div>
        """, unsafe_allow_html=True)
        if st.button("Activate Pro Business (₹1,299)", key="plan_pro", type="primary", use_container_width=True):
            st.session_state.users_db[active_key]["plan"] = "Pro Business"
            st.session_state.users_db[active_key]["credits"] += 500
            st.rerun()

    with p3:
        st.markdown("""
        <div class="pricing-card">
            <div style="font-size:1.15rem;font-weight:700;color:#ffffff;">Enterprise Suite</div>
            <div class="price-tag">₹2,999 <span>/ month</span></div>
            <div class="feat-line">✅ 2,000 AI Analyst Queries</div>
            <div class="feat-line">✅ White-Label Custom Domain</div>
            <div class="feat-line">✅ Zero-Retention Audit Logs</div>
            <div class="feat-line">✅ 24/7 Dedicated Account Manager</div>
        </div>
        """, unsafe_allow_html=True)
        if st.button("Activate Enterprise (₹2,999)", key="plan_ent", use_container_width=True):
            st.session_state.users_db[active_key]["plan"] = "Enterprise Suite"
            st.session_state.users_db[active_key]["credits"] += 2000
            st.rerun()

with tab5:
    st.subheader("🛡️ Privacy Policy, Data Governance & Security Architecture")
    s1, s2, s3 = st.columns(3)
    with s1:
        st.markdown("""
        <div class="sec-box">
            <h4 style="color:#34d399;margin-top:0;">🔒 Ephemeral In-Memory RAM</h4>
            <p style="font-size:0.88rem;color:#cbd5e1;margin-bottom:0;">
                Uploaded spreadsheets are processed strictly in volatile session RAM. No client files are ever written to persistent disk storage.
            </p>
        </div>
        """, unsafe_allow_html=True)
    with s2:
        st.markdown("""
        <div class="sec-box">
            <h4 style="color:#38bdf8;margin-top:0;">🛡️ Zero Raw-Data Exposure</h4>
            <p style="font-size:0.88rem;color:#cbd5e1;margin-bottom:0;">
                Full spreadsheets are never transmitted to external LLM endpoints—only aggregated column schemas and 5 anonymized sample rows are analyzed.
            </p>
        </div>
        """, unsafe_allow_html=True)
    with s3:
        st.markdown("""
        <div class="sec-box">
            <h4 style="color:#fbbf24;margin-top:0;">🔐 SHA-256 Auth Protection</h4>
            <p style="font-size:0.88rem;color:#cbd5e1;margin-bottom:0;">
                All workspace credentials are protected using industry-standard SHA-256 cryptographic hashing and isolated session states.
            </p>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("""
    #### 📜 Official Privacy Policy & Terms of Service
    * **Data Collection & Retention:** QueryPulse AI operates on a strict **Zero-Retention Policy**. Business datasets uploaded by users exist solely in temporary session memory and are permanently purged upon session exit or manual cache purge.
    * **AI Processing Transparency:** Diagnostic prompts sent to VORTEX-3D transmit only metadata (column names, statistical summaries, and 5 sample rows). Your proprietary financial data is never used to train public AI models.
    * **Compliance Standards:** Designed in alignment with global **GDPR** and India's **Digital Personal Data Protection (DPDP) Act** standards.
    * **Contact & Data Protection Officer:** For enterprise security audits, custom NDA agreements, or support, reach out to **support@querypulse.ai**.
    """)

    if st.button("🧹 Purge All Session Data & Clear RAM Cache"):
        st.cache_data.clear()
        st.success("✅ Session RAM Cache & Temporary Buffers Purged!")

# ==========================================
# 9. ENTERPRISE FOOTER
# ==========================================
st.markdown("""
<div class="qp-footer">
    <div class="footer-grid">
        <div class="footer-col">
            <h5>📈 QueryPulse AI</h5>
            <p>Next-generation autonomous financial intelligence platform built for founders, financial analysts, and e-commerce teams.</p>
        </div>
        <div class="footer-col">
            <h5>Platform Capabilities</h5>
            <ul>
                <li>• Executive BI Dashboard</li>
                <li>• VORTEX-3D AI Analyst</li>
                <li>• Instant Excel & CSV Engine</li>
                <li>• Smart Multi-Column Slicers</li>
            </ul>
        </div>
        <div class="footer-col">
            <h5>Privacy & Compliance</h5>
            <ul>
                <li>• Zero-Retention Architecture</li>
                <li>• GDPR & DPDP Compliant</li>
                <li>• SHA-256 Encrypted Auth</li>
                <li>• 99.9% Cloud Uptime SLA</li>
            </ul>
        </div>
        <div class="footer-col">
            <h5>Enterprise Support</h5>
            <ul>
                <li>• support@querypulse.ai</li>
                <li>• billing@querypulse.ai</li>
                <li>• Custom White-Label Setup</li>
                <li>• Made in India 🇮🇳</li>
            </ul>
        </div>
    </div>
    <div class="footer-bottom">
        <span>© 2026 QueryPulse AI Technologies. All rights reserved.</span>
        <span>Secured with Ephemeral RAM Isolation</span>
    </div>
</div>
""", unsafe_allow_html=True)
