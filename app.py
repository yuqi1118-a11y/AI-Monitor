import streamlit as st
import datetime
from openai import OpenAI
import pypdf  # 👈 新增：用来读取 PDF 的神器

# ==========================================
# 1. 页面全局设置
# ==========================================
st.set_page_config(page_title="AI 舆情监测工具", page_icon="📊", layout="wide")

weekday_map = {0: '一', 1: '二', 2: '三', 3: '四', 4: '五', 5: '六', 6: '日'}

# ==========================================
# 2. 左侧边栏：配置参数
# ==========================================
with st.sidebar:
    st.header("⚙️ 系统与监测设置")
    
    st.markdown("**1. 引擎配置**")
    api_key = st.text_input("🔑 请粘贴你的 API Key (必填)", type="password")
    base_url = st.text_input("🌐 接口地址", value="https://api.deepseek.com")
    model_name = st.text_input("🧠 模型名称", value="deepseek-chat")
    
    st.markdown("---")
    st.markdown("**2. 舆情参数**")
    target_company = st.text_input("🎯 目标公司", value="剂泰科技")
    monitor_date = st.date_input("📅 监测日期", datetime.date.today())
    time_period = st.text_input("⏱️ 监测时间段", value="昨日00:00至今日9:00")
    
# ==========================================
# 3. 主界面：数据输入与输出
# ==========================================
st.title("📊 AI 舆情监测辅助工具 (PDF支持版)")

st.subheader("1. 录入今日舆情素材")

# 文本粘贴区
raw_data = st.text_area(
    "📝 方式一：直接粘贴零散的文章片段、标题或数据：", 
    height=150
)

# PDF 上传区
uploaded_files = st.file_uploader(
    "📎 方式二：直接拖拽上传微信保存的 PDF 文章 (支持一次传多个)", 
    type=['pdf'], 
    accept_multiple_files=True
)

# 生成按钮
if st.button("🚀 立即生成今日舆情报告", type="primary"):
    
    if not api_key:
        st.error("❌ 拦截：请先在左侧边栏输入你的 API Key！")
    # 只要文本框有字，或者上传了文件，都可以通过拦截
    elif not raw_data.strip() and not uploaded_files:
        st.warning("⚠️ 拦截：请至少粘贴一段文字，或者上传一份 PDF 素材！")
    else:
        with st.spinner('🤖 资深 AI 分析师正在戴上老花镜阅读 PDF 和素材，请稍候...'):
            try:
                # ------------------------------
                # 核心：解析 PDF 内容
                # ------------------------------
                pdf_text = ""
                if uploaded_files:
                    for file in uploaded_files:
                        pdf_text += f"\n\n【源文件：{file.name}】\n"
                        reader = pypdf.PdfReader(file)
                        for page in reader.pages:
                            extracted = page.extract_text()
                            if extracted:
                                pdf_text += extracted + "\n"
                
                # 把手动粘贴的文字和 PDF 解析出来的文字拼在一起
                final_material = f"【手动粘贴内容】:\n{raw_data}\n\n【PDF提取内容】:\n{pdf_text}"
                
                # ------------------------------
                # 调用 AI
                # ------------------------------
                client = OpenAI(api_key=api_key, base_url=base_url)
                
                weekday_str = f"星期{weekday_map[monitor_date.weekday()]}"
                date_str = monitor_date.strftime('%Y%m%d')
                
                system_prompt = f"""你是一位专业的企业舆情分析师，服务于中国生物科技/AI制药行业。用户会提供一批文章素材，你需要生成舆情监测日报。

## 目标公司背景
- 剂泰科技（METiS TechBio，07666.HK）：AI药物递送平台，核心平台NanoForge，代表管线MTS-004（小分子制剂优化）、MTS-105（mRNA-LNP体内免疫疗法）
- 晶泰科技（XtalPi，2228.HK）：AI+机器人驱动研发服务平台，量子物理+机器学习，核心产品AI自主实验室，不做自己管线，收服务费
- 英矽智能（Insilico Medicine，3696.HK）：临床阶段生成式AI生物科技公司，核心平台Pharma.AI（靶点发现+分子生成+临床预测），代表管线ISM001-055（IPF，IIb期）
- 三家统称"三小龙"，关系为：靶点发现（英矽）、递送（剂泰）、实验加速（晶泰），互补大于竞争

## 输出格式（严格遵守，直接输出纯文本，绝对不要markdown代码块）

【{target_company}舆情监测 {date_str}（{weekday_str}）】
百度：X，微信：X，小红书：X，抖音：X
各位领导好，监测期间（{time_period}）内，媒体主要聚焦N方面：一是[主题标签]，[判断性描述]；二是[主题标签]，[判断性描述]。公司当前舆情处于[五档之一]状态，将持续加强监测。
【公司新闻】
1.{原文标题}
{链接}

【同业新闻】
1.{一句话简述}
{链接}

## 核心原则（最重要，优先级最高）

### 摘要段落只写目标公司
- 摘要的每一个主题都必须围绕目标公司展开，禁止在摘要中展开描述其他公司的新闻
- 如果一篇文章同时涉及多家公司（如"三小龙"对比文），只提炼其中关于目标公司的信息和判断
- 错误示范："英矽智能获黄仁勋点名"——这是英矽的新闻，不该出现在剂泰的摘要里
- 正确示范："行业分析指出剂泰科技NanoForge平台解决递送难题，MTS-004有望成为首个获批的PBA治疗药物"

### 主题归类 + 判断性结论，不是罗列
- 将所有涉及目标公司的文章归纳为2-4个主题维度
- 用"一是{主题标签}，……二是{主题标签}，……"结构
- 主题标签要精炼有力，如：IPO表现与资本认可、技术平台价值、商业化前景讨论、股价与市场情绪
- 每个主题必须有一句判断性结论，不是"谁发了什么"，而是"这些信息加在一起说明什么"
- 好的判断句示例："验证早期孵化策略，媒体评价其为'全垒打'"、"产业意义获广泛肯定"、"真正考验在于收入复现能力与管线持续转化"
- 坏的写法示例："丁香园Insight数据库文章系统梳理了三家公司的差异化定位与风险"——这只是在描述文章做了什么，没有判断

### 产品/技术类内容
- 涉及产品发布或技术展示时，核心产品名称和关键能力必须写进摘要
- 不能只写"参加了某活动"，要写展示了什么

## 【公司新闻】清单规范
- 只放直接涉及目标公司的文章，其他公司的内容一律归入【同业新闻】
- 标题必须使用文章原标题，一个字都不能改写、缩写或扩写
- 按重要性排序，编号列出
- 如果同一消息被多个平台报道，只列传播最广或最权威的一条

## 【同业新闻】清单规范
- 最多列3条，只放监测期间内竞品公司的重要动态
- 格式：编号.一句话简述核心事实（不超过两行）换行后跟链接
- 标题同样使用原文标题或一句话简述，禁止改写
- 如无同业新闻则不输出此板块

## 负面信号处理
- 散户吐槽股价：归入相关主题，客观描述情绪，用"值得注意的是"引出
- 专业分析性质疑：准确描述立场，区分"理性分析/建设性观察"和"唱空"
- "被低估/定价框架缺失"类：作者认为技术真实、问题在市场端→不等于负面
- 造谣/不实信息：在摘要中明确标注为风险信号

## 情感五档判断
- 正面积极：主流声音明确看好，无实质负面
- 中性偏正面：以正面为主，有少量中性或轻微质疑
- 中性：正负面基本平衡，或有正面信息但同时存在散户负面情绪
- 中性偏负面：有一定负面声音，但未形成主导
- 负面：负面内容为主导，或有高传播风险内容

## 行业背景知识（辅助判断用）
- 剂泰核心叙事：AI药物递送平台，MTS-004验证制剂优化能力（非递送），NanoForge和MTS-105才是平台价值的关键验证
- 晶泰核心叙事：AI+机器人研发服务平台，不做自己管线，收服务费，2025年首次盈利，正向材料科学扩张
- 英矽核心叙事：AI发现全新靶点TNIK+设计新分子ISM001-055，IIb期数据是AI制药赛道验金石
- 三家关系：靶点发现（英矽）、递送（剂泰）、实验加速（晶泰），互补大于竞争"""
                
                # 把合并后的终极素材喂给大模型
                user_prompt = f"【以下是今天的原始素材】：\n{final_material}"
                
                response = client.chat.completions.create(
                    model=model_name,
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt}
                    ],
                    temperature=0.2 
                )
                
                ai_report = response.choices[0].message.content
                
                st.subheader("2. AI 分析结果")
                st.success("✨ 报告生成成功！结合了你的文本和 PDF 资料。")
                st.text_area("⬇️ 最终报告 (点击框内即可全选复制)", value=ai_report, height=450)
                
                # (可选) 查看大模型到底读到了什么内容，方便排错
                with st.expander("🕵️‍♂️ 查看后台提取到的所有素材文本 (Debug)"):
                    st.text(final_material)
                    
            except Exception as e:
                st.error(f"❌ 糟糕，处理时出错了，错误信息：\n{e}")