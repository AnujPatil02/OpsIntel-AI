"""
Export Actions. CSV is fully real (native download). Excel requires
openpyxl (add to requirements.txt if not already present). PDF is a
disabled placeholder button, exactly as the spec allows ("future
placeholder if not implemented") rather than faking a working export.
"""
import io
import streamlit as st
import pandas as pd
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib import colors as rl_colors
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import cm


def _dataframe_to_pdf_bytes(df: pd.DataFrame, title: str) -> bytes:
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=landscape(A4),
                             leftMargin=1.5*cm, rightMargin=1.5*cm,
                             topMargin=1.5*cm, bottomMargin=1.5*cm)
    styles = getSampleStyleSheet()
    elements = [Paragraph(title, styles["Heading2"]), Spacer(1, 0.4*cm)]
    table_data = [list(df.columns)] + df.astype(str).values.tolist()
    t = Table(table_data, repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), rl_colors.HexColor("#16213e")),
        ("TEXTCOLOR", (0, 0), (-1, 0), rl_colors.white),
        ("FONTSIZE", (0, 0), (-1, -1), 7),
        ("GRID", (0, 0), (-1, -1), 0.5, rl_colors.grey),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [rl_colors.whitesmoke, rl_colors.white]),
    ]))
    elements.append(t)
    doc.build(elements)
    return buf.getvalue()

def export_row(df: pd.DataFrame, filename_base: str, key_prefix: str):
    c1, c2, c3 = st.columns(3)
    with c1:
        st.download_button("Export CSV", df.to_csv(index=False).encode("utf-8"),
                           file_name=f"{filename_base}.csv", mime="text/csv",
                           key=f"{key_prefix}_csv", use_container_width=True)
    with c2:
        try:
            buf = io.BytesIO()
            df.to_excel(buf, index=False, engine="openpyxl")
            st.download_button("Export Excel", buf.getvalue(), file_name=f"{filename_base}.xlsx",
                               mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                               key=f"{key_prefix}_xlsx", use_container_width=True)
        except ImportError:
            st.button("Export Excel", key=f"{key_prefix}_xlsx_disabled", disabled=True,
                      use_container_width=True, help="Requires: pip install openpyxl")
        with c3:
            try:
                pdf_bytes = _dataframe_to_pdf_bytes(df, filename_base.replace("_", " ").title())
                st.download_button("Export PDF", pdf_bytes, file_name=f"{filename_base}.pdf",
                               mime="application/pdf", key=f"{key_prefix}_pdf", use_container_width=True)
            except Exception:
                st.button("Export PDF", key=f"{key_prefix}_pdf_disabled", disabled=True,
                      use_container_width=True, help="PDF export failed to generate")