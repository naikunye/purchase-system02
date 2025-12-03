import streamlit as st
import pandas as pd
import os
from datetime import datetime
from PIL import Image

# === 1. 页面配置与 Apple 风格 CSS 定制 ===
st.set_page_config(page_title="探行智能代采系统 Pro", layout="wide", page_icon="🍎")

# 注入 CSS 以实现“苹果风”极简界面
st.markdown("""
<style>
    /* 全局背景色 - Apple 浅灰 */
    .stApp {
        background-color: #F5F5F7;
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
    }
    
    /* 侧边栏样式 */
    [data-testid="stSidebar"] {
        background-color: #FFFFFF;
        border-right: 1px solid #E5E5E5;
    }

    /* 卡片样式 - 模拟 iOS 组件 */
    .css-card {
        background-color: #FFFFFF;
        border-radius: 18px;
        padding: 20px;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05);
        margin-bottom: 20px;
        transition: transform 0.2s;
    }
    .css-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 20px rgba(0, 0, 0, 0.08);
    }
    
    /* 标题样式 */
    h1, h2, h3 {
        color: #1D1D1F;
        font-weight: 600;
    }
    
    /* 按钮样式 - Apple Blue */
    .stButton>button {
        background-color: #0071E3;
        color: white;
        border-radius: 20px;
        border: none;
        padding: 10px 24px;
        font-weight: 500;
    }
    .stButton>button:hover {
        background-color: #0077ED;
    }

    /* 状态标签颜色 */
    .status-badge {
        padding: 4px 12px;
        border-radius: 12px;
        font-size: 12px;
        font-weight: 600;
    }
</style>
""", unsafe_allow_html=True)

# === 2. 系统配置与数据管理 ===
DATA_FILE = 'purchase_data.csv'
IMG_DIR = 'images'

# 确保图片文件夹存在
if not os.path.exists(IMG_DIR):
    os.makedirs(IMG_DIR)

def load_data():
    if not os.path.exists(DATA_FILE):
        df = pd.DataFrame(columns=[
            "ID", "商品名称", "图片路径", "规格", "数量", "平台", 
            "美元原价", "汇率", "人民币成本", "代采售价", "利润", 
            "购买方", "物流状态", "录入时间"
        ])
        df.to_csv(DATA_FILE, index=False)
    return pd.read_csv(DATA_FILE)

def save_data(df):
    df.to_csv(DATA_FILE, index=False)

def save_image(uploaded_file):
    if uploaded_file is None:
        return None
    # 给图片起个唯一的名字，防止重名覆盖
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    file_path = os.path.join(IMG_DIR, f"{timestamp}_{uploaded_file.name}")
    with open(file_path, "wb") as f:
        f.write(uploaded_file.getbuffer())
    return file_path

# === 3. 侧边栏：极简录入 ===
st.sidebar.title("Add New Item")
st.sidebar.markdown("填写代采信息")

with st.sidebar.form("entry_form", clear_on_submit=True):
    st.subheader("商品详情 (Product)")
    col_u1, col_u2 = st.columns(2)
    with col_u1:
        p_name = st.text_input("商品名称", placeholder="例如: AirPods Max")
    with col_u2:
        p_sku = st.text_input("规格/SKU", placeholder="Silver")
    
    p_img = st.file_uploader("上传图片 (拖拽上传)", type=['png', 'jpg', 'jpeg'])
    
    st.subheader("美淘财务 (Finance)")
    # 智能功能：默认汇率设置
    current_rate = st.number_input("当前美元汇率", value=7.25, step=0.01)
    
    col_f1, col_f2 = st.columns(2)
    with col_f1:
        usd_price = st.number_input("美元原价 ($)", min_value=0.0, format="%.2f")
    with col_f2:
        # 自动计算人民币成本
        cny_cost = usd_price * current_rate
        st.markdown(f"<div style='padding-top:30px; color:#86868b; font-size:14px'>≈ ¥{cny_cost:.2f} 成本</div>", unsafe_allow_html=True)

    sell_price = st.number_input("代采收取客户 (¥)", min_value=0.0, format="%.2f")
    
    st.subheader("物流与来源 (Logistics)")
    p_platform = st.selectbox("采购平台", ["Amazon US", "eBay", "Costco", "BestBuy", "Walmart", "Target", "官网直购", "其他"])
    c_info = st.text_area("收货人信息", placeholder="姓名 电话 省市区街道...", height=80)
    
    submitted = st.form_submit_button("＋ 添加到系统")

    if submitted and p_name:
        img_path = save_image(p_img)
        profit = sell_price - (usd_price * current_rate)
        
        new_data = {
            "ID": datetime.now().strftime("%f"), # 简单ID
            "商品名称": p_name,
            "图片路径": img_path if img_path else "",
            "规格": p_sku,
            "数量": 1, # 默认为1，可扩展
            "平台": p_platform,
            "美元原价": usd_price,
            "汇率": current_rate,
            "人民币成本": round(usd_price * current_rate, 2),
            "代采售价": sell_price,
            "利润": round(profit, 2),
            "购买方": c_info,
            "物流状态": "待采购",
            "录入时间": datetime.now().strftime("%Y-%m-%d %H:%M")
        }
        df = load_data()
        df = pd.concat([pd.DataFrame([new_data]), df], ignore_index=True)
        save_data(df)
        st.success("已添加")

# === 4. 主界面：仪表盘与画廊 ===

# 顶部标题区
col_h1, col_h2 = st.columns([3, 1])
with col_h1:
    st.title("探行智能代采系统")
    st.markdown("<div style='color:#86868b; margin-top:-15px'>Tanxing Intelligent Procurement System</div>", unsafe_allow_html=True)
with col_h2:
    # 模拟时钟
    us_time = datetime.utcnow().strftime('%H:%M')
    st.markdown(f"""
    <div style='text-align:right; color:#1D1D1F;'>
        <div style='font-size:12px; color:#86868b'>US Time (EST)</div>
        <div style='font-size:24px; font-weight:600'>{us_time}</div>
    </div>
    """, unsafe_allow_html=True)

st.divider()

# 数据读取
df = load_data()

# 顶部数据卡片 (KPI)
if not df.empty:
    kpi1, kpi2, kpi3, kpi4 = st.columns(4)
    
    # 计算样式
    total_profit = df['利润'].sum()
    pending_count = len(df[df['物流状态'] == '待采购'])
    
    with kpi1:
        st.markdown(f"""
        <div class='css-card'>
            <div style='color:#86868b; font-size:14px'>总代采利润</div>
            <div style='font-size:28px; font-weight:700; color:#1D1D1F'>¥{total_profit:,.0f}</div>
        </div>
        """, unsafe_allow_html=True)
        
    with kpi2:
        st.markdown(f"""
        <div class='css-card'>
            <div style='color:#86868b; font-size:14px'>待处理订单</div>
            <div style='font-size:28px; font-weight:700; color:#FF3B30'>{pending_count}</div>
        </div>
        """, unsafe_allow_html=True)

# 核心功能区：视图切换
view_mode = st.radio("视图模式", ["画廊视图 (Gallery)", "列表视图 (List)"], horizontal=True, label_visibility="collapsed")

if df.empty:
    st.info("暂无数据，请在左侧添加第一件商品。")
else:
    # === 画廊视图 (Apple Style Cards) ===
    if "画廊" in view_mode:
        # 每行显示 3 个商品
        cols = st.columns(3)
        for index, row in df.iterrows():
            with cols[index % 3]:
                # 利润颜色逻辑
                profit_color = "#34C759" if row['利润'] > 0 else "#FF3B30"
                
                # 图片显示逻辑
                img_html = ""
                if row['图片路径'] and os.path.exists(row['图片路径']):
                    # 这里使用了 Streamlit 的 image 组件，但在 HTML 布局中我们直接用 st.image 会把布局打乱
                    # 所以我们把卡片分为上半部分(图)和下半部分(文)
                    with st.container():
                        st.markdown("<div style='background:white; border-radius:18px; padding:15px; box-shadow:0 2px 10px rgba(0,0,0,0.05); margin-bottom:20px;'>", unsafe_allow_html=True)
                        
                        # 显示图片
                        st.image(row['图片路径'], use_container_width=True)
                        
                        # 显示文字详情
                        st.markdown(f"""
                        <div style='margin-top:10px;'>
                            <div style='font-weight:600; font-size:18px; color:#1D1D1F'>{row['商品名称']}</div>
                            <div style='color:#86868b; font-size:13px; margin-bottom:8px'>{row['规格']} · {row['平台']}</div>
                            
                            <div style='display:flex; justify-content:space-between; align-items:center; border-top:1px solid #F5F5F7; padding-top:10px;'>
                                <div>
                                    <div style='font-size:12px; color:#86868b'>成本 ${row['美元原价']}</div>
                                    <div style='font-size:16px; font-weight:600'>¥{row['代采售价']}</div>
                                </div>
                                <div style='text-align:right'>
                                    <div style='font-size:12px; color:#86868b'>利润</div>
                                    <div style='font-size:16px; font-weight:600; color:{profit_color}'>+{row['利润']}</div>
                                </div>
                            </div>
                            
                            <div style='margin-top:10px; padding:8px; background:#F5F5F7; border-radius:8px; font-size:12px; color:#1D1D1F'>
                                📍 {str(row['购买方'])[:15]}...
                            </div>
                        </div>
                        </div>
                        """, unsafe_allow_html=True)
                        
                        # 操作按钮 (简化版)
                        c1, c2 = st.columns(2)
                        if c1.button("发货", key=f"ship_{index}"):
                             # 实际应用需要连接数据库更新状态
                            st.toast(f"{row['商品名称']} 状态已更新为：已发货")
                        if c2.button("删除", key=f"del_{index}"):
                            # 实际应用需要添加删除逻辑
                            st.toast("请在列表视图中管理删除")
                        
                        st.markdown("</div>", unsafe_allow_html=True)

    # === 列表视图 (详细数据) ===
    else:
        st.markdown("### 详细订单表")
        st.dataframe(
            df, 
            use_container_width=True, 
            column_config={
                "图片路径": st.column_config.ImageColumn("商品图"),
                "美元原价": st.column_config.NumberColumn("原价(USD)", format="$%.2f"),
                "人民币成本": st.column_config.NumberColumn("成本(CNY)", format="¥%.2f"),
                "利润": st.column_config.NumberColumn("利润", format="¥%.2f"),
            }
        )