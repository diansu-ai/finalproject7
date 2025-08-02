import streamlit as st
import json
import time
import os
import requests
import base64
import re
from datetime import datetime
import locale
import numpy as np
import pandas as pd
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from io import BytesIO

# Set locale untuk format angka Indonesia
try:
    locale.setlocale(locale.LC_ALL, 'id_ID.UTF-8')
except:
    try:
        locale.setlocale(locale.LC_ALL, 'Indonesian_Indonesia.1252')
    except:
        pass

def format_number_with_separator(value):
    """Format angka dengan pemisah ribuan"""
    if value is None:
        return ""
    return f"{value:,}".replace(",", ".")

def format_currency_input(value):
    """Format input currency dengan pemisah ribuan"""
    if value is None or value == 0:
        return ""
    return f"{value:,}".replace(",", ".")

def parse_currency_input(input_str):
    """Parse input currency string ke integer"""
    if not input_str:
        return 0
    # Hapus semua karakter non-digit kecuali titik
    cleaned = ''.join(c for c in input_str if c.isdigit() or c == '.')
    # Hapus titik dan konversi ke integer
    return int(cleaned.replace('.', ''))

# Financial Calculator Functions
def calculate_financials(user_data):
    # Hitung net worth
    assets = user_data['tabungan'] + user_data['investasi'] + user_data['properti']
    liabilities = user_data['kpr'] + user_data['kartu_kredit'] + user_data['pinjaman_lain']
    net_worth = assets - liabilities
    
    # Hitung rasio keuangan
    pendapatan_total = user_data['pendapatan_tetap'] + user_data['pendapatan_variabel']
    pengeluaran_total = user_data['pengeluaran_wajib'] + user_data['pengeluaran_diskresioner']
    
    liquidity_ratio = user_data['tabungan'] / (pengeluaran_total / 12)  # dalam bulan
    dti_ratio = (user_data['kpr'] + user_data['kartu_kredit'] + user_data['pinjaman_lain']) / pendapatan_total
    savings_rate = (pendapatan_total - pengeluaran_total) / pendapatan_total
    
    # Indikator tambahan
    emergency_fund_ratio = user_data['tabungan'] / (pengeluaran_total / 12)  # dalam bulan
    investment_ratio = user_data['investasi'] / assets if assets > 0 else 0
    debt_ratio = liabilities / assets if assets > 0 else 0
    cash_flow_ratio = (pendapatan_total - pengeluaran_total) / pendapatan_total
    
    # Proyeksi tujuan keuangan
    goal_projections = []
    for goal in user_data['tujuan']:
        future_val = future_value(
            goal['target'], 
            years=goal['tahun'], 
            inflation_rate=0.05  # asumsi inflasi 5%
        )
        monthly_payment = monthly_savings(
            future_val, 
            years=goal['tahun'], 
            return_rate=0.1  # asumsi return 10% p.a.
        )
        goal_projections.append({
            'nama': goal['nama'],
            'target_sekarang': goal['target'],
            'target_masa_depan': future_val,
            'setoran_bulanan': monthly_payment,
            'jangka_waktu': goal['tahun']
        })
    
    # Analisis AI yang lebih komprehensif
    ai_analysis = generate_ai_analysis(user_data, net_worth, dti_ratio, savings_rate, 
                                     emergency_fund_ratio, investment_ratio, debt_ratio, cash_flow_ratio)
    
    return {
        'net_worth': net_worth,
        'liquidity_ratio': round(liquidity_ratio, 1),
        'dti_ratio': round(dti_ratio, 2),
        'savings_rate': savings_rate,
        'emergency_fund_ratio': round(emergency_fund_ratio, 1),
        'investment_ratio': round(investment_ratio, 2),
        'debt_ratio': round(debt_ratio, 2),
        'cash_flow_ratio': round(cash_flow_ratio, 2),
        'goal_projections': goal_projections,
        'recommendations': ai_analysis['recommendations'],
        'risk_assessment': ai_analysis['risk_assessment'],
        'financial_health_score': ai_analysis['financial_health_score'],
        'action_plan': ai_analysis['action_plan']
    }

def future_value(present_value, years, inflation_rate):
    return present_value * (1 + inflation_rate) ** years

def monthly_savings(future_value, years, return_rate):
    n = years * 12
    r = return_rate / 12
    return (future_value * r) / ((1 + r) ** n - 1)

def display_goals_table(goals, st_obj=None):
    """
    Display financial goals in a clean table format
    Args:
        goals: List of goal dictionaries
        st_obj: Streamlit object (optional, for better error handling)
    """
    if not goals:
        if st_obj:
            st_obj.warning("Tidak ada tujuan keuangan yang diinput")
        return
    
    try:
        # Create a clean table display
        if st_obj:
            st_obj.subheader("📊 Tabel Target Keuangan")
            
            # Create table data
            table_data = []
            for goal in goals:
                table_data.append({
                    "Tujuan": goal['nama'],
                    "Target Sekarang": f"Rp {goal['target_sekarang']:,.0f}",
                    "Target Masa Depan": f"Rp {goal['target_masa_depan']:,.0f}",
                    "Jangka Waktu": f"{goal['jangka_waktu']} tahun",
                    "Setoran Bulanan": f"Rp {goal['setoran_bulanan']:,.0f}"
                })
            
            # Display as a nice table
            if table_data:
                df = pd.DataFrame(table_data)
                st_obj.dataframe(
                    df,
                    use_container_width=True,
                    hide_index=True,
                    column_config={
                        "Tujuan": st.column_config.TextColumn("Tujuan", width="medium"),
                        "Target Sekarang": st.column_config.TextColumn("Target Sekarang", width="medium"),
                        "Target Masa Depan": st.column_config.TextColumn("Target Masa Depan", width="medium"),
                        "Jangka Waktu": st.column_config.TextColumn("Jangka Waktu", width="small"),
                        "Setoran Bulanan": st.column_config.TextColumn("Setoran Bulanan", width="medium")
                    }
                )
            
            # Additional summary
            st_obj.markdown("---")
            st_obj.subheader("📈 Ringkasan Target Keuangan")
            
            total_current = sum(goal['target_sekarang'] for goal in goals)
            total_future = sum(goal['target_masa_depan'] for goal in goals)
            total_monthly = sum(goal['setoran_bulanan'] for goal in goals)
            
            col1, col2, col3 = st_obj.columns(3)
            with col1:
                st_obj.metric(
                    "Total Target Sekarang",
                    f"Rp {total_current:,.0f}",
                    help="Total semua target keuangan saat ini"
                )
            with col2:
                st_obj.metric(
                    "Total Target Masa Depan",
                    f"Rp {total_future:,.0f}",
                    help="Total semua target keuangan di masa depan"
                )
            with col3:
                st_obj.metric(
                    "Total Setoran Bulanan",
                    f"Rp {total_monthly:,.0f}",
                    help="Total setoran bulanan yang diperlukan"
                )
        
    except Exception as e:
        if st_obj:
            st_obj.error(f"Error displaying goals: {str(e)}")
            # Fallback to simple list
            st_obj.write("**Target Keuangan:**")
            for goal in goals:
                st_obj.write(f"- **{goal['nama']}**: Rp {goal['target_sekarang']:,.0f} → Rp {goal['target_masa_depan']:,.0f} (Setoran: Rp {goal['setoran_bulanan']:,.0f}/bulan)")
        else:
            print(f"Error displaying goals: {str(e)}")
            print("**Target Keuangan:**")
            for goal in goals:
                print(f"- {goal['nama']}: Rp {goal['target_sekarang']:,.0f} → Rp {goal['target_masa_depan']:,.0f} (Setoran: Rp {goal['setoran_bulanan']:,.0f}/bulan)")

def generate_ai_analysis(user_data, net_worth, dti, savings_rate, emergency_fund_ratio, 
                        investment_ratio, debt_ratio, cash_flow_ratio):
    """Analisis AI yang lebih komprehensif dengan skor kesehatan keuangan"""
    
    # Hitung Financial Health Score (0-100)
    score = 0
    max_score = 100
    
    # Emergency Fund (25 points)
    if emergency_fund_ratio >= 6:
        score += 25
    elif emergency_fund_ratio >= 3:
        score += 15
    elif emergency_fund_ratio >= 1:
        score += 5
    
    # Debt-to-Income Ratio (20 points)
    if dti <= 0.3:
        score += 20
    elif dti <= 0.4:
        score += 15
    elif dti <= 0.5:
        score += 10
    elif dti <= 0.6:
        score += 5
    
    # Savings Rate (20 points)
    if savings_rate >= 0.3:
        score += 20
    elif savings_rate >= 0.2:
        score += 15
    elif savings_rate >= 0.1:
        score += 10
    elif savings_rate >= 0.05:
        score += 5
    
    # Investment Ratio (15 points)
    if investment_ratio >= 0.5:
        score += 15
    elif investment_ratio >= 0.3:
        score += 10
    elif investment_ratio >= 0.1:
        score += 5
    
    # Debt Ratio (20 points)
    if debt_ratio <= 0.3:
        score += 20
    elif debt_ratio <= 0.5:
        score += 15
    elif debt_ratio <= 0.7:
        score += 10
    elif debt_ratio <= 0.9:
        score += 5
    
    # Generate recommendations
    recommendations = []
    
    # Emergency Fund Analysis
    monthly_expenses = (user_data['pengeluaran_wajib'] + user_data['pengeluaran_diskresioner'])
    emergency_fund_target = monthly_expenses * 6
    if emergency_fund_ratio < 6:
        recommendations.append(f"🚨 **Dana Darurat**: Saat ini {emergency_fund_ratio:.1f} bulan. Target: 6 bulan (Rp {emergency_fund_target:,.0f})")
    
    # Debt Analysis
    if dti > 0.4:
        recommendations.append(f"⚠️ **Rasio Utang**: {dti:.2f} (tinggi). Target: <0.4")
    elif dti > 0.3:
        recommendations.append(f"📊 **Rasio Utang**: {dti:.2f} (sedang). Target: <0.3")
    else:
        recommendations.append(f"✅ **Rasio Utang**: {dti:.2f} (baik)")
    
    # Savings Analysis
    if savings_rate < 0.2:
        recommendations.append(f"💰 **Savings Rate**: {savings_rate:.1%} (rendah). Target: >20%")
    elif savings_rate < 0.3:
        recommendations.append(f"📈 **Savings Rate**: {savings_rate:.1%} (sedang). Target: >30%")
    else:
        recommendations.append(f"🎯 **Savings Rate**: {savings_rate:.1%} (excellent)")
    
    # Investment Analysis
    if investment_ratio < 0.3:
        recommendations.append(f"📊 **Alokasi Investasi**: {investment_ratio:.1%} (rendah). Target: >30%")
    else:
        recommendations.append(f"✅ **Alokasi Investasi**: {investment_ratio:.1%} (baik)")
    
    # Risk Assessment
    risk_level = "LOW"
    if dti > 0.5 or emergency_fund_ratio < 3 or savings_rate < 0.1:
        risk_level = "HIGH"
    elif dti > 0.4 or emergency_fund_ratio < 6 or savings_rate < 0.2:
        risk_level = "MEDIUM"
    
    # Action Plan
    action_plan = []
    if emergency_fund_ratio < 6:
        action_plan.append("1. **Prioritas Utama**: Bangun dana darurat 6 bulan pengeluaran")
    if dti > 0.4:
        action_plan.append("2. **Kendalikan Utang**: Lunasi utang berbiaya tinggi terlebih dahulu")
    if savings_rate < 0.2:
        action_plan.append("3. **Tingkatkan Tabungan**: Kurangi pengeluaran diskresioner")
    if investment_ratio < 0.3:
        action_plan.append("4. **Diversifikasi Investasi**: Alokasikan 30% aset untuk investasi")
    
    # Asset Allocation Recommendation berdasarkan profil risiko
    risk_profile = user_data.get('risk_profile', 3)
    risk_allocation = {
        1: (20, 80),  # Konservatif: 20% saham, 80% pendapatan tetap
        2: (35, 65),  # Moderat Konservatif: 35% saham, 65% pendapatan tetap
        3: (50, 50),  # Seimbang: 50% saham, 50% pendapatan tetap
        4: (70, 30),  # Agresif: 70% saham, 30% pendapatan tetap
        5: (90, 10)   # Sangat Agresif: 90% saham, 10% pendapatan tetap
    }
    
    equity_pct, fixed_pct = risk_allocation.get(risk_profile, (50, 50))
    action_plan.append(f"5. **Alokasi Aset**: {equity_pct}% saham, {fixed_pct}% pendapatan tetap (sesuai profil risiko)")
    
    return {
        'recommendations': "\n\n".join(recommendations),
        'risk_assessment': risk_level,
        'financial_health_score': score,
        'action_plan': "\n\n".join(action_plan)
    }

# AI Chat Functions
def get_ai_response(prompt, model="deepseek/deepseek-r1-0528-qwen3-8b:free", api_key=None):
    if not api_key:
        return "Error: API key tidak tersedia. Silakan masukkan API key OpenRouter."
    
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.7,
        "max_tokens": 1000
    }
    
    try:
        response = requests.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers=headers,
            json=payload,
            timeout=30
        )
        response.raise_for_status()
        return response.json()['choices'][0]['message']['content']
    except Exception as e:
        return f"Maaf, terjadi kesalahan: {str(e)}"

# Report Generator Functions
def clean_text_for_pdf(text):
    """Remove Unicode characters and emojis that cause encoding issues"""
    if not text:
        return ""
    
    # First, replace specific problematic characters
    replacements = {
        '✅': '[OK]',
        '⚠️': '[WARNING]',
        '🚨': '[ALERT]',
        '💡': '[TIP]',
        '💰': '[MONEY]',
        '📊': '[CHART]',
        '🎯': '[TARGET]',
        '🔧': '[TOOL]',
        '📈': '[TREND]',
        '📋': '[LIST]',
        '📝': '[NOTE]',
        '🤖': '[AI]',
        '💬': '[CHAT]',
        '📥': '[DOWNLOAD]',
        '🏥': '[HEALTH]',
        '→': '->',
        '←': '<-',
        '⇒': '=>',
        '⇐': '<=',
        '–': '-',
        '—': '-',
        '"': '"',
        '"': '"',
        ''': "'",
        ''': "'",
        '…': '...',
        '°': ' degrees',
        '×': 'x',
        '÷': '/',
        '±': '+/-',
        '≤': '<=',
        '≥': '>=',
        '≠': '!=',
        '≈': '~',
        '∞': 'infinity',
        '∑': 'sum',
        '∏': 'product',
        '√': 'sqrt',
        '∫': 'integral',
        '∂': 'partial',
        '∆': 'delta',
        '∇': 'nabla',
        'α': 'alpha',
        'β': 'beta',
        'γ': 'gamma',
        'δ': 'delta',
        'ε': 'epsilon',
        'θ': 'theta',
        'λ': 'lambda',
        'μ': 'mu',
        'π': 'pi',
        'σ': 'sigma',
        'φ': 'phi',
        'ω': 'omega',
        '₀': '0',
        '₁': '1',
        '₂': '2',
        '₃': '3',
        '₄': '4',
        '₅': '5',
        '₆': '6',
        '₇': '7',
        '₈': '8',
        '₉': '9',
        '⁰': '0',
        '¹': '1',
        '²': '2',
        '³': '3',
        '⁴': '4',
        '⁵': '5',
        '⁶': '6',
        '⁷': '7',
        '⁸': '8',
        '⁹': '9',
    }
    
    # Apply replacements
    for unicode_char, replacement in replacements.items():
        text = text.replace(unicode_char, replacement)
    
    # Remove any remaining non-ASCII characters
    text = re.sub(r'[^\x00-\x7F]+', '', text)
    
    return text

def generate_pdf_report(user_data):
    """Generate PDF report using ReportLab"""
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=72, leftMargin=72, topMargin=72, bottomMargin=18)
    
    # Get styles
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=16,
        spaceAfter=30,
        alignment=TA_CENTER,
        textColor=colors.darkblue
    )
    
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=14,
        spaceAfter=12,
        spaceBefore=20,
        textColor=colors.darkblue
    )
    
    normal_style = ParagraphStyle(
        'CustomNormal',
        parent=styles['Normal'],
        fontSize=11,
        spaceAfter=6,
        alignment=TA_LEFT
    )
    
    # Build story
    story = []
    
    # Title
    story.append(Paragraph("Laporan Perencanaan Keuangan", title_style))
    story.append(Spacer(1, 12))
    story.append(Paragraph(f"Tanggal: {datetime.now().strftime('%d %B %Y')}", normal_style))
    story.append(Spacer(1, 20))
    
    # Profil Klien
    story.append(Paragraph("Profil Klien", heading_style))
    profile_data = [
        f"Nama: {clean_text_for_pdf(user_data['nama'])}",
        f"Usia: {user_data['usia']} tahun",
        f"Usia Pensiun: {user_data['usia_pensiun']} tahun",
        f"Status Keluarga: {clean_text_for_pdf(user_data['status_keluarga'])}"
    ]
    for line in profile_data:
        story.append(Paragraph(line, normal_style))
    story.append(Spacer(1, 12))
    
    # Analisis Keuangan
    analysis = user_data['analysis']
    story.append(Paragraph("Analisis Keuangan", heading_style))
    
    # Create financial data table
    financial_data = [
        ['Indikator', 'Nilai'],
        ['Net Worth', f"Rp {analysis['net_worth']:,.0f}"],
        ['Rasio Likuiditas', f"{analysis['liquidity_ratio']} bulan"],
        ['Debt-to-Income Ratio', f"{analysis['dti_ratio']:.2f}"],
        ['Savings Rate', f"{analysis['savings_rate']:.2%}"],
        ['Dana Darurat', f"{analysis['emergency_fund_ratio']} bulan"],
        ['Rasio Investasi', f"{analysis['investment_ratio']:.1%}"],
        ['Rasio Utang', f"{analysis['debt_ratio']:.1%}"],
        ['Cash Flow Ratio', f"{analysis['cash_flow_ratio']:.1%}"]
    ]
    
    financial_table = Table(financial_data, colWidths=[2*inch, 3*inch])
    financial_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 12),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    story.append(financial_table)
    story.append(Spacer(1, 12))
    
    # Financial Health Score
    story.append(Paragraph("Skor Kesehatan Keuangan", heading_style))
    health_score = analysis['financial_health_score']
    if health_score >= 80:
        status = "Excellent"
        color = colors.green
    elif health_score >= 60:
        status = "Good"
        color = colors.blue
    elif health_score >= 40:
        status = "Fair"
        color = colors.orange
    else:
        status = "Poor"
        color = colors.red
    
    score_style = ParagraphStyle(
        'ScoreStyle',
        parent=normal_style,
        textColor=color,
        fontSize=12,
        fontName='Helvetica-Bold'
    )
    story.append(Paragraph(f"Skor: {health_score}/100 - Status: {status}", score_style))
    story.append(Spacer(1, 12))
    
    # Risk Assessment
    story.append(Paragraph("Penilaian Risiko", heading_style))
    risk_level = analysis['risk_assessment']
    risk_style = ParagraphStyle(
        'RiskStyle',
        parent=normal_style,
        textColor=colors.red if risk_level == "HIGH" else colors.orange if risk_level == "MEDIUM" else colors.green,
        fontSize=12,
        fontName='Helvetica-Bold'
    )
    story.append(Paragraph(f"Tingkat Risiko: {risk_level}", risk_style))
    story.append(Spacer(1, 12))
    
    # Rekomendasi
    story.append(Paragraph("Rekomendasi", heading_style))
    recommendations = clean_text_for_pdf(analysis['recommendations'])
    for line in recommendations.split('\n'):
        if line.strip():
            story.append(Paragraph(f"• {line.strip()}", normal_style))
    story.append(Spacer(1, 12))
    
    # Action Plan
    story.append(Paragraph("Rencana Aksi", heading_style))
    action_plan = clean_text_for_pdf(analysis['action_plan'])
    for line in action_plan.split('\n'):
        if line.strip():
            story.append(Paragraph(f"• {line.strip()}", normal_style))
    story.append(Spacer(1, 12))
    
    # Tujuan Keuangan
    story.append(Paragraph("Tujuan Keuangan", heading_style))
    goals_data = [['Tujuan', 'Target Sekarang', 'Target Masa Depan', 'Jangka Waktu', 'Setoran Bulanan']]
    
    for goal in analysis['goal_projections']:
        goals_data.append([
            clean_text_for_pdf(goal['nama']),
            f"Rp {goal['target_sekarang']:,.0f}",
            f"Rp {goal['target_masa_depan']:,.0f}",
            f"{goal['jangka_waktu']} tahun",
            f"Rp {goal['setoran_bulanan']:,.0f}"
        ])
    
    goals_table = Table(goals_data, colWidths=[1.5*inch, 1.2*inch, 1.2*inch, 0.8*inch, 1.2*inch])
    goals_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 10),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('FONTSIZE', (0, 1), (-1, -1), 9),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
    ]))
    story.append(goals_table)
    story.append(Spacer(1, 12))
    
    # Chat History (if available)
    if 'messages' in user_data and user_data['messages']:
        story.append(Paragraph("Riwayat Konsultasi AI", heading_style))
        for i, msg in enumerate(user_data['messages'], 1):
            role = "Klien" if msg['role'] == 'user' else "AI Advisor"
            content = clean_text_for_pdf(msg['content'])
            story.append(Paragraph(f"{i}. [{role}]: {content}", normal_style))
            story.append(Spacer(1, 6))
    
    # Build PDF
    try:
        doc.build(story)
        pdf_bytes = buffer.getvalue()
        buffer.close()
        return pdf_bytes
    except Exception as e:
        # Fallback: return a simple error message
        buffer.close()
        error_buffer = BytesIO()
        error_doc = SimpleDocTemplate(error_buffer, pagesize=A4)
        error_story = [
            Paragraph("Error Generating Report", title_style),
            Spacer(1, 12),
            Paragraph(f"Tidak dapat menghasilkan laporan PDF: {str(e)}", normal_style)
        ]
        error_doc.build(error_story)
        error_pdf = error_buffer.getvalue()
        error_buffer.close()
        return error_pdf

# Konfigurasi tampilan
st.set_page_config(
    page_title="Financial Planning Advisor",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS untuk tampilan Apple-style
st.markdown("""
<style>
    .stApp {
        max-width: 1200px;
        margin: 0 auto;
        font-family: -apple-system, BlinkMacSystemFont, sans-serif;
    }
    .header {
        background: linear-gradient(135deg, #6a11cb 0%, #2575fc 100%);
        color: white;
        padding: 2rem;
        border-radius: 15px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        margin-bottom: 2rem;
    }
    .card {
        background: white;
        border-radius: 10px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.05);
        padding: 1.5rem;
        margin-bottom: 1.5rem;
    }
    .stButton>button {
        background: linear-gradient(135deg, #6a11cb 0%, #2575fc 100%);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 0.5rem 1rem;
        font-weight: 500;
    }
    .chat-container {
        max-height: 600px;
        overflow-y: auto;
        border: 1px solid #e0e0e0;
        border-radius: 10px;
        padding: 1rem;
        background: #f8f9fa;
    }
    .chat-message {
        margin-bottom: 1rem;
        padding: 0.5rem;
        border-radius: 8px;
    }
    .user-message {
        background: #e3f2fd;
        border-left: 4px solid #2196f3;
    }
    .assistant-message {
        background: #f3e5f5;
        border-left: 4px solid #9c27b0;
    }
</style>
""", unsafe_allow_html=True)

# Session state management
def init_session_state():
    if 'step' not in st.session_state:
        st.session_state.step = 1
    if 'user_data' not in st.session_state:
        st.session_state.user_data = {}
    if 'analysis_done' not in st.session_state:
        st.session_state.analysis_done = False
    if 'chat_history' not in st.session_state:
        st.session_state.chat_history = []

# Header aplikasi
def show_header():
    st.markdown("""
    <div class="header">
        <h1>💰 Financial Planning Advisor</h1>
        <p>Solusi lengkap perencanaan keuangan pribadi berbasis AI</p>
    </div>
    """, unsafe_allow_html=True)

# Form input data klien
def client_info_form():
    with st.form("client_info"):
        st.subheader("📝 Profil Klien")
        cols = st.columns(2)
        st.session_state.user_data['nama'] = cols[0].text_input("Nama Lengkap")
        st.session_state.user_data['usia'] = cols[1].number_input("Usia", min_value=18, max_value=100, value=30)
        
        cols = st.columns(2)
        st.session_state.user_data['usia_pensiun'] = cols[0].number_input("Usia Pensiun", min_value=40, max_value=80, value=60)
        st.session_state.user_data['status_keluarga'] = cols[1].selectbox(
            "Status Keluarga", 
            ["Lajang", "Menikah", "Menikah + Anak"]
        )
        
        st.divider()
        st.subheader("💵 Arus Kas Bulanan (IDR)")
        cols = st.columns(2)
        
        # Pendapatan Tetap
        pendapatan_tetap_input = cols[0].text_input(
            "Pendapatan Tetap", 
            value="10.000.000",
            help="Masukkan angka dengan format: 10.000.000"
        )
        st.session_state.user_data['pendapatan_tetap'] = parse_currency_input(pendapatan_tetap_input)
        
        # Pendapatan Variabel
        pendapatan_variabel_input = cols[1].text_input(
            "Pendapatan Variabel", 
            value="2.000.000",
            help="Masukkan angka dengan format: 2.000.000"
        )
        st.session_state.user_data['pendapatan_variabel'] = parse_currency_input(pendapatan_variabel_input)
        
        cols = st.columns(2)
        
        # Pengeluaran Wajib
        pengeluaran_wajib_input = cols[0].text_input(
            "Pengeluaran Wajib", 
            value="5.000.000",
            help="Masukkan angka dengan format: 5.000.000"
        )
        st.session_state.user_data['pengeluaran_wajib'] = parse_currency_input(pengeluaran_wajib_input)
        
        # Pengeluaran Diskresioner
        pengeluaran_diskresioner_input = cols[1].text_input(
            "Pengeluaran Diskresioner", 
            value="3.000.000",
            help="Masukkan angka dengan format: 3.000.000"
        )
        st.session_state.user_data['pengeluaran_diskresioner'] = parse_currency_input(pengeluaran_diskresioner_input)
        
        st.divider()
        st.subheader("🏦 Aset & Liabilitas (IDR)")
        cols = st.columns(2)
        
        # Saldo Tabungan
        tabungan_input = cols[0].text_input(
            "Saldo Tabungan", 
            value="5.000.000",
            help="Masukkan angka dengan format: 5.000.000"
        )
        st.session_state.user_data['tabungan'] = parse_currency_input(tabungan_input)
        
        # Nilai Investasi
        investasi_input = cols[1].text_input(
            "Nilai Investasi", 
            value="10.000.000",
            help="Masukkan angka dengan format: 10.000.000"
        )
        st.session_state.user_data['investasi'] = parse_currency_input(investasi_input)
        
        cols = st.columns(2)
        
        # Nilai Properti
        properti_input = cols[0].text_input(
            "Nilai Properti", 
            value="0",
            help="Masukkan angka dengan format: 500.000.000"
        )
        st.session_state.user_data['properti'] = parse_currency_input(properti_input)
        
        # Sisa KPR
        kpr_input = cols[1].text_input(
            "Sisa KPR", 
            value="0",
            help="Masukkan angka dengan format: 200.000.000"
        )
        st.session_state.user_data['kpr'] = parse_currency_input(kpr_input)
        
        cols = st.columns(2)
        
        # Tagihan Kartu Kredit
        kartu_kredit_input = cols[0].text_input(
            "Tagihan Kartu Kredit", 
            value="0",
            help="Masukkan angka dengan format: 1.000.000"
        )
        st.session_state.user_data['kartu_kredit'] = parse_currency_input(kartu_kredit_input)
        
        # Pinjaman Lainnya
        pinjaman_lain_input = cols[1].text_input(
            "Pinjaman Lainnya", 
            value="0",
            help="Masukkan angka dengan format: 5.000.000"
        )
        st.session_state.user_data['pinjaman_lain'] = parse_currency_input(pinjaman_lain_input)
        
        st.divider()
        st.subheader("🎯 Tujuan Keuangan")
        goals = []
        with st.container():
            cols = st.columns([3,2,2,1])
            cols[0].markdown("**Nama Tujuan**")
            cols[1].markdown("**Target Dana (IDR)**")
            cols[2].markdown("**Jangka Waktu (Tahun)**")
            cols[3].markdown("**Prioritas**")
            
            for i in range(3):
                cols = st.columns([3,2,2,1])
                goal_name = cols[0].text_input(f"Tujuan {i+1}", key=f"goal_name_{i}", value="")
                
                # Goal Amount dengan format currency
                goal_amount_input = cols[1].text_input(
                    f"Jumlah", 
                    key=f"goal_amount_{i}", 
                    value="0",
                    help="Masukkan angka dengan format: 50.000.000"
                )
                goal_amount = parse_currency_input(goal_amount_input)
                
                # Tampilkan nilai yang sudah diformat
                if goal_amount > 0:
                    cols[1].write(f"💡 **{format_currency_input(goal_amount)}**")
                
                goal_years = cols[2].number_input(f"Tahun", key=f"goal_years_{i}", min_value=1, value=5)
                goal_priority = cols[3].selectbox(f"Prioritas", [1,2,3], key=f"goal_priority_{i}")
                
                if goal_name:
                    goals.append({
                        "nama": goal_name,
                        "target": goal_amount,
                        "tahun": goal_years,
                        "prioritas": goal_priority
                    })
        
        st.session_state.user_data['tujuan'] = goals
        
        st.divider()
        st.subheader("📊 Profil Risiko")
        
        # Risk profile options dengan keterangan
        risk_options = {
            1: "Sangat Rendah - Konservatif",
            2: "Rendah - Moderat Konservatif", 
            3: "Sedang - Seimbang",
            4: "Tinggi - Agresif",
            5: "Sangat Tinggi - Sangat Agresif"
        }
        
        selected_risk = st.selectbox(
            "Pilih Profil Risiko Anda",
            options=list(risk_options.keys()),
            format_func=lambda x: f"{x} - {risk_options[x]}",
            index=2  # Default ke level 3 (Sedang)
        )
        
        st.session_state.user_data['risk_profile'] = selected_risk
        
        # Tampilkan keterangan risiko
        risk_description = {
            1: "💚 **Konservatif**: Fokus pada keamanan modal, investasi di deposito dan obligasi pemerintah",
            2: "🟢 **Moderat Konservatif**: Kombinasi deposito dan reksadana pendapatan tetap",
            3: "🟡 **Seimbang**: Alokasi 50% saham, 50% pendapatan tetap",
            4: "🟠 **Agresif**: Mayoritas investasi di saham dan reksadana saham",
            5: "🔴 **Sangat Agresif**: Hampir seluruhnya investasi di saham dan instrumen berisiko tinggi"
        }
        
        st.info(risk_description[selected_risk])
        
        if st.form_submit_button("Lakukan Analisis Keuangan"):
            st.session_state.step = 2
            st.session_state.analysis_done = True
            st.rerun()

# Tampilkan hasil analisis
def show_financial_analysis():
    st.subheader("📊 Hasil Analisis Keuangan")
    
    # Lakukan perhitungan
    analysis = calculate_financials(st.session_state.user_data)
    st.session_state.user_data['analysis'] = analysis
    
    # Tampilkan metrik utama
    st.subheader("📊 Indikator Keuangan Utama")
    cols = st.columns(4)
    cols[0].metric("Net Worth", f"Rp {analysis['net_worth']:,.0f}")
    cols[1].metric("Rasio Likuiditas", f"{analysis['liquidity_ratio']} bulan")
    cols[2].metric("Debt-to-Income", f"{analysis['dti_ratio']:.2f}")
    cols[3].metric("Savings Rate", f"{analysis['savings_rate']:.2%}")
    
    # Tampilkan indikator tambahan
    st.subheader("📈 Indikator Tambahan")
    cols = st.columns(4)
    cols[0].metric("Dana Darurat", f"{analysis['emergency_fund_ratio']} bulan")
    cols[1].metric("Rasio Investasi", f"{analysis['investment_ratio']:.1%}")
    cols[2].metric("Rasio Utang", f"{analysis['debt_ratio']:.1%}")
    cols[3].metric("Cash Flow Ratio", f"{analysis['cash_flow_ratio']:.1%}")
    
    # Financial Health Score
    st.subheader("🏥 Financial Health Score")
    health_score = analysis['financial_health_score']
    if health_score >= 80:
        color = "green"
        status = "Excellent"
    elif health_score >= 60:
        color = "orange"
        status = "Good"
    elif health_score >= 40:
        color = "yellow"
        status = "Fair"
    else:
        color = "red"
        status = "Poor"
    
    st.metric("Skor Kesehatan Keuangan", f"{health_score}/100", delta=status)
    
    # Risk Assessment
    risk_level = analysis['risk_assessment']
    if risk_level == "LOW":
        risk_color = "green"
        risk_icon = "✅"
    elif risk_level == "MEDIUM":
        risk_color = "orange"
        risk_icon = "⚠️"
    else:
        risk_color = "red"
        risk_icon = "🚨"
    
    st.metric("Tingkat Risiko", f"{risk_icon} {risk_level}")
    
    # Profil Risiko User
    user_risk_profile = st.session_state.user_data.get('risk_profile', 3)
    risk_profile_names = {
        1: "Konservatif",
        2: "Moderat Konservatif",
        3: "Seimbang", 
        4: "Agresif",
        5: "Sangat Agresif"
    }
    
    risk_profile_colors = {
        1: "💚",
        2: "🟢", 
        3: "🟡",
        4: "🟠",
        5: "🔴"
    }
    
    st.metric(
        "Profil Risiko Anda", 
        f"{risk_profile_colors[user_risk_profile]} {risk_profile_names[user_risk_profile]}"
    )
    
    # Tampilkan tabel target keuangan
    st.subheader("🎯 Proyeksi Tujuan Keuangan")
    try:
        display_goals_table(analysis['goal_projections'], st)
    except Exception as e:
        st.error(f"Error displaying financial projections: {str(e)}")
        # Fallback: show goals as list
        st.write("**Target Keuangan:**")
        for goal in analysis['goal_projections']:
            st.write(f"- **{goal['nama']}**: Rp {goal['target_sekarang']:,.0f} → Rp {goal['target_masa_depan']:,.0f} (Setoran: Rp {goal['setoran_bulanan']:,.0f}/bulan)")
    
    # AI Analysis
    st.subheader("🤖 AI Powered Analysis")
    
    # Recommendations
    with st.expander("📋 Rekomendasi Keuangan", expanded=True):
        st.markdown(analysis['recommendations'])
    
    # Action Plan
    with st.expander("📝 Rencana Aksi", expanded=True):
        st.markdown(analysis['action_plan'])
    
    # Chat konsultasi
    st.divider()
    st.subheader("💬 Konsultasi dengan AI Advisor")
    ai_chat_section()
    
    # Download report section at the bottom
    st.divider()
    st.subheader("📥 Unduh Laporan Lengkap")
    col1, col2 = st.columns([1, 1])
    
    with col1:
        if st.button("📄 Generate PDF Report", use_container_width=True):
            # Add chat history to user_data for PDF
            user_data_with_chat = st.session_state.user_data.copy()
            if 'messages' in st.session_state:
                user_data_with_chat['messages'] = st.session_state.messages
            
            report_bytes = generate_pdf_report(user_data_with_chat)
            st.session_state.report_bytes = report_bytes
            st.success("✅ Laporan PDF berhasil dibuat!")
    
    with col2:
        if 'report_bytes' in st.session_state:
            st.download_button(
                label="📥 Download PDF",
                data=st.session_state.report_bytes,
                file_name="financial_report.pdf",
                mime="application/pdf",
                use_container_width=True
            )
        else:
            st.info("Klik 'Generate PDF Report' terlebih dahulu")

# Section AI Chat
def ai_chat_section():
    st.info("Anda dapat berkonsultasi lebih lanjut dengan AI Financial Advisor")
    
    # Input OpenRouter API Key
    with st.expander("🔑 Konfigurasi API Key", expanded=False):
        api_key = st.text_input(
            "OpenRouter API Key", 
            type="password",
            help="Masukkan API key dari OpenRouter. Dapatkan di https://openrouter.ai/keys"
        )
        
        if not api_key:
            st.warning("⚠️ Masukkan API Key untuk menggunakan fitur chat AI")
            return
    
    # Pilih model AI
    model_options = {
        "deepseek/deepseek-r1-0528-qwen3-8b:free": "DeepSeek R1",
        "qwen/qwen3-235b-a22b:free": "Qwen 3 235B",
        "google/gemma-3-12b-it:free": "Gemma 3 12B"
    }
    selected_model = st.selectbox(
        "Pilih Model AI", 
        list(model_options.keys()), 
        format_func=lambda x: model_options[x]
    )
    
    # Inisialisasi chat dengan persistent storage
    if 'messages' not in st.session_state:
        st.session_state.messages = [
            {"role": "assistant", "content": "Hai! Saya AI Financial Advisor. Bagaimana saya bisa membantu perencanaan keuangan Anda hari ini?"}
        ]
    
    # Chat controls
    col1, col2, col3 = st.columns([1, 2, 1])
    with col1:
        if st.button("🗑️ Clear Chat", help="Hapus semua riwayat chat", use_container_width=True):
            st.session_state.messages = [
                {"role": "assistant", "content": "Hai! Saya AI Financial Advisor. Bagaimana saya bisa membantu perencanaan keuangan Anda hari ini?"}
            ]
            st.rerun()
    
    with col2:
        st.write(f"💬 **{len(st.session_state.messages)} pesan dalam chat**")
    
    with col3:
        if st.button("📋 Export Chat", help="Ekspor riwayat chat", use_container_width=True):
            chat_text = ""
            for msg in st.session_state.messages:
                role = "Klien" if msg['role'] == 'user' else "AI Advisor"
                chat_text += f"[{role}]: {msg['content']}\n\n"
            
            st.download_button(
                label="📥 Download Chat",
                data=chat_text,
                file_name="chat_history.txt",
                mime="text/plain",
                use_container_width=True
            )
    
    # Chat container dengan scrollable area
    st.markdown("---")
    st.markdown("### 💬 Riwayat Percakapan")
    
    # Container untuk chat messages
    chat_container = st.container()
    with chat_container:
        # Tampilkan semua pesan dengan auto-scroll
        for i, msg in enumerate(st.session_state.messages):
            if msg["role"] == "user":
                st.chat_message("user").write(msg["content"])
            else:
                st.chat_message("assistant").write(msg["content"])
    
    # Input pengguna di bagian bawah
    st.markdown("---")
    st.markdown("### 💭 Tanya AI Advisor")
    
    if prompt := st.chat_input("Tanyakan seputar perencanaan keuangan...", key="chat_input"):
        # Tambahkan pesan user
        st.session_state.messages.append({"role": "user", "content": prompt})
        
        # Tampilkan pesan user
        st.chat_message("user").write(prompt)
        
        # Dapatkan respons dari AI
        with st.spinner("🤖 AI Advisor sedang berpikir..."):
            context = json.dumps(st.session_state.user_data)
            full_prompt = f"""
            Anda adalah financial advisor profesional. Berikut data klien:
            {context}
            
            Pertanyaan: {prompt}
            
            Berikan jawaban yang informatif dan praktis dalam bahasa Indonesia.
            """
            response = get_ai_response(full_prompt, selected_model, api_key)
        
        # Tambahkan dan tampilkan respons AI
        st.session_state.messages.append({"role": "assistant", "content": response})
        st.chat_message("assistant").write(response)
        
        # Auto-scroll ke bawah
        st.rerun()

# Main App Flow
def main():
    init_session_state()
    show_header()
    
    if st.session_state.step == 1:
        client_info_form()
    elif st.session_state.step == 2:
        show_financial_analysis()

if __name__ == "__main__":
    main()