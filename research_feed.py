import streamlit as st
import random
import requests
import xml.etree.ElementTree as ET
from datetime import datetime

# --- 配置区域 ---
# 在这里修改你想关注的 arXiv 领域，例如: 'cs.AI' (人工智能), 'cs.CV' (计算机视觉), 'physics:cond-mat' (凝聚态物理)
ARXIV_CATEGORY = 'cs.AI' 
# --- 配置结束 ---

# 1. 静态数据库：科研经验与建议
tips_database = [
    "💡 **写作建议**：先写大纲，再填内容。不要试图一次写出完美的句子，先写完，再修改。",
    "💡 **心态调整**：被拒稿是常态。Reviewer #2 只是在帮你完善你的论证，不要针对个人。",
    "💡 **工具推荐**：试试用 Zotero 或 Obsidian 整理今天的文献，哪怕只整理一篇。",
    "💡 **每日一问**：你现在的实验是为了验证哪个具体的 hypothesis？",
    "💡 **休息提醒**：番茄钟响了吗？站起来走走，大脑在后台处理问题时往往效率更高。",
    "💡 **阅读技巧**：不要从头读到尾。先看 Title, Abstract, Figures, Conclusion。感兴趣再看 Methods。",
    "💡 **代码规范**：今天的代码，现在的你如果不写注释，明天的你就看不懂了。",
    "💡 **沟通**：如果不确定导师想要什么，现在就发邮件去问，而不是猜两周。",
    "💡 **陷阱**：不要用“整理文献”来逃避“思考”和“写作”。",
    "💡 **真理**：Done is better than perfect."
]

# 2. 动态功能：从 arXiv 获取最新论文 (模拟刷新的快感)
def get_arxiv_papers(category):
    try:
        # 查询最近提交的论文
        url = f'http://export.arxiv.org/api/query?search_query=cat:{category}&start=0&max_results=20&sortBy=submittedDate&sortOrder=descending'
        response = requests.get(url, timeout=5)
        root = ET.fromstring(response.content)
        
        papers = []
        ns = {'atom': 'http://www.w3.org/2005/Atom'}
        for entry in root.findall('atom:entry', ns):
            title = entry.find('atom:title', ns).text.replace('\n', ' ').strip()
            link = entry.find('atom:id', ns).text
            summary = entry.find('atom:summary', ns).text.replace('\n', ' ').strip()[:200] + "..."
            papers.append({"title": title, "link": link, "summary": summary})
        
        return papers
    except Exception as e:
        return []

# --- 页面 UI 设计 ---
st.set_page_config(page_title="Research Focus Feed", page_icon="🎓", layout="centered")

# 标题
st.title("🎓 科研替代多巴胺")
st.caption(f"当前时间: {datetime.now().strftime('%H:%M')} | 别刷朋友圈了，看看这个。")

st.divider()

# 随机决定这次刷新展示什么组合
mode = random.choice(['tip', 'paper', 'mix'])

# 模块 A: 科研锦囊
if mode in ['tip', 'mix']:
    st.subheader("💡 今天的科研锦囊")
    quote = random.choice(tips_database)
    st.info(quote)

# 模块 B: 论文轮盘
if mode in ['paper', 'mix']:
    st.subheader(f"📄 最新 arXiv 论文 ({ARXIV_CATEGORY})")
    
    # 缓存机制，避免每次点按钮都重新请求API（如果需要每次强制新请求，可去掉@st.cache_data）
    if 'papers' not in st.session_state:
        with st.spinner('正在去 arXiv 搬运最新知识...'):
            st.session_state.papers = get_arxiv_papers(ARXIV_CATEGORY)
    
    if st.session_state.papers:
        # 每次从列表中随机抽1篇展示，制造稀缺感
        paper = random.choice(st.session_state.papers)
        st.markdown(f"**[{paper['title']}]({paper['link']})**")
        st.caption(paper['summary'])
    else:
        st.warning("连接 arXiv 失败，专注于手头的工作吧！")

st.divider()

# 交互按钮 (核心功能：提供刷新的动作)
col1, col2, col3 = st.columns([1, 2, 1])
with col2:
    if st.button("🔄 再来一点灵感 (Refresh)", type="primary", use_container_width=True):
        # 这里的逻辑是空的，因为Streamlit点击按钮会自动重新运行整个脚本
        # 我们可以顺便清除缓存，强制获取新论文（可选）
        if 'papers' in st.session_state:
            del st.session_state.papers # 强制下次请求新列表
            pass

# 底部防沉迷
st.markdown("""
<style>
.footer {font-size:12px; color: grey; text-align: center; margin-top: 50px;}
</style>
<div class="footer">获取到灵感了吗？那就关掉网页开始工作吧。</div>
""", unsafe_allow_html=True)