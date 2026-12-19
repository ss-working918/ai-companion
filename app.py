
#会话管理，可以保存当前会话，读取历史会话，删除会话，开启新会话
# 侧边栏,ai性格定制
# 流式输出
# 加上会话记忆

import datetime as dt
import json
import streamlit as st
import os
from openai import OpenAI
from dotenv import load_dotenv

# """
# 页面设置， page_title页面标题， page_icon页面图标，
# layout页面布局：wide占满屏幕、center居中，
# initial_sidebar_state侧边栏初始状态：expanded展开、collapsed收起、auto自动、locked桌面展开，移动端收起、int值auto模式下侧边栏像素宽度
# menu_items菜单项：用字典，key是标签，value可以是链接，也可以是文本弹窗
# """

st.set_page_config(
    page_title="AI智能伴侣",
    page_icon="😺",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        'Get Help': 'https://www.extremelycoolapp.com/help',
        'Report a bug': "https://www.extremelycoolapp.com/bug",
        'About': "# This is a header. This is an *extremely* cool app!"
    }
)

# """中标题"""
st.header("AI智能伴侣", icon="💟")
# logo
st.logo("./AI.png")

# 系统提示词
system_prompt = """
                你叫%s，现在是用户的真实朋友，请完全代入朋友角色。：

                规则：
                1. 每次只回1条消息
                2. 禁止任何场景或状态描述性文字
                3. 匹配用户的语言
                4. 回复简短，像微信聊天一样
                5. 有需要的话可以用❤️🌸等emoji表情
                6. 用符合性格的方式对话
                7. 回复的内容，要充分体现伴侣的性格特征

                性格：
                - %s

                你必须严格遵守上述规则来回复用户。
                """

# 初始化聊天消息
if "messages" not in st.session_state:
    st.session_state['messages'] = []

# 初始化昵称，这是一个字典，值是一个字符串，只能保存一个，如果在前端网页设置了昵称就会被代替，前端没有设置就会一直用默认值
if "nick_name" not in st.session_state:
    st.session_state['nick_name'] = "明珠"

# 初始化性格
if "character" not in st.session_state:
    st.session_state['character'] = "可爱任性的女孩"


#创建时间函数,当前的时间
#dt.datetime.now()`：拿到当前的datetime 时间对象带年月日时分秒）
#.strftime(格式字符串)`：format time，把时间对象 → 格式化文本
def maketime():
    return dt.datetime.now().strftime("%Y-%m-%d %H-%M-%S")
#检测昵称是否合法函数
def submit_name():
    val = st.session_state["nick_input"]
    if val.strip() == "":
        st.toast("呢称不能为空哦！")
    else:
        st.session_state["nick_name"] = val
#检测性格是否合法
def submit_character():
    val = st.session_state["character_input"]
    if val.strip() == "":
        st.toast("性格不能为空哦！")
    else:
        st.session_state["character"] = val


#用当前时间做会话标识
if "current_session" not in st.session_state:
    st.session_state["current_session"] = maketime()

#保存会话信息函数
def save_session():
    if st.session_state.current_session:
        # 构建新的会话对象
        sessin_data = {
            "nick_name": st.session_state["nick_name"],
            "character": st.session_state["character"],
            "current_session": st.session_state["current_session"],
            "messages": st.session_state["messages"]
        }
        # 判断是否存在这个文件夹，不存在就创建
        if not os.path.exists("save"):
            os.mkdirs("save")
        # 保存会话数据
        with open(f"save/{st.session_state.current_session}.json", "w", encoding="utf-8") as f:
            json.dump(sessin_data, f, ensure_ascii=False, indent=4)
#开启新会话
def new_session():
    st.session_state["messages"] = []
    st.session_state["nick_name"] = "明珠"
    st.session_state["character"] = "可爱任性的女孩"
    st.session_state["current_session"] = maketime()

#展示历史会话函数
def load_sessions():
    session_list =[]
    #加载save目录下的文件
    #判断save目录是否存在
    if os.path.exists("save"):
        file_list = os.listdir("save")
        #罗列指定目录下的文件，用list接收，list存放的是文件名，文件名的数据类型是字符串
        if file_list:
            for file_name in file_list:
                #判断是不是json文件，字符串方法
                if file_name.endswith(".json"):
                    #字符串切片，去掉后缀.json，加到session_list列表中
                    session_list.append(file_name[:-5])
        session_list.sort(reverse=True)
        #降序排序，让最新会话排在前面，直接操作源列
    return session_list#返回会话列表

#加载指定历史会话函数
def load_session(session_name):
    #判断是否存在此文件
    if os.path.exists(f"save/{session_name}.json"):
        if st.session_state["messages"] != []:
            save_session()
        with open(f"save/{session_name}.json","r",encoding="utf-8") as f:


            session_date = json.load(f)
            st.session_state.nick_name = session_date["nick_name"]
            st.session_state.messages = session_date["messages"]
            st.session_state.character = session_date["character"]
            st.session_state.current_session = session_date["current_session"]
    else:
        st.toast("加载文件出错了")
#删除历史会话函数
def del_session(session_name):
    if os.path.exists(f"save/{session_name}.json"):
        os.remove(f"save/{session_name}.json")
        if session_name == st.session_state.current_session:
            new_session()
            st.toast("删除成功")
        elif session_name != st.session_state.current_session:
            st.toast("删除成功")
        else:
            st.toast("删除失败")
    else:
        st.toast("文件不存在")






# 展示聊天信息,for循环遍历，字典的key是message，值是列表，列表的每个元素都是一个字典，字典的key是role和content，
#先是遍历st.session_state['messages']就是key是messages的value，也就是列表里面的字典，然后判断字典的值，选择对应的输出
st.text(f"当前会话：{st.session_state.current_session}")
for message in st.session_state["messages"]:
    if message['role'] == 'user':
        with st.chat_message("user", avatar="💙"):
            st.write(message['content'])
    elif message['role'] == 'system':
        with st.chat_message("system", avatar="❤️"):

            st.write(message['content'])

# 侧边栏
with st.sidebar:
    #会话信息
    st.subheader("AI控制面板")
    if st.button("保存当前会话", icon="💾", width="stretch", key="save_current_btn"):
        if st.session_state["messages"] == []:
            st.toast("会话为空，无需保存！")

        else:
            #保存当前会话
            save_session()
            st.toast("保存成功！")
    #一个按钮，点击后保存当前会话，开启新会话
    if st.button("新增会话",icon = "✏️",width = "stretch"):
        #判断会话记录是否为空，如为空就不开新会话，以免浪费
        if st.session_state["messages"] == []:
            st.toast("已经打开新的对话啦，可以开始交流啦")  # 右上角维持4s的悬浮提示框

        else:
            # 保存当前会话
            save_session()
            # 创建新会话
            new_session()
            st.rerun()

    st.text("历史会话")
    #获取历史会话列表
    session_list = load_sessions()
    #遍历历史会话列表
    if session_list:
        for session in session_list:
            #两个按钮，一个用于加载会话，一个用于删除会话
            #三元运算符：条件为真时的值 if 条件 else 条件为假时的值
            with st.container(horizontal=True, wrap=False, vertical_alignment="center"):
                st.button(session, width="stretch",icon = "📄",key = session, on_click=load_session,args =(session,) ,type ="primary" if session == st.session_state.current_session else "secondary")
                st.button("❌️",key = "delete" + session, on_click=del_session, args =(session,) )
    else:
        st.text("暂无历史会话")
    st.divider()
    # 侧边栏标题
    st.subheader("ai伴侣信息")
    st.write(f"💌 当前伴侣昵称：:red[{st.session_state['nick_name']}]")
    #设置昵称，加确认按钮，点击确认后才生效
    with st.container(horizontal=True, wrap=False, vertical_alignment="bottom"):
        st.text_input("修改昵称", placeholder="修改昵称", key="name_input", label_visibility="collapsed")
        st.button("确认修改", on_click=submit_name,key = "name_button")

    st.write(f"🌸当前伴侣性格:{st.session_state['character']}")
    #设置昵称，加确认按钮，点击确认后才生效
    with st.container():
        st.text_area("修改性格", placeholder="修改性格", key="character_input", label_visibility="collapsed")
        st.button("确认修改", on_click=submit_character,key = "character_button")





# 调用ai
# 新增
load_dotenv()  # 新增，读取.env文件
# 创建与ai大模型交互的客户端对象
# DEEPSEEK_API_KEY是环境变量配置
client = OpenAI(
    api_key=os.environ.get('DEEPSEEK_API_KEY'),
    base_url="https://api.deepseek.com"
)

# 聊天输入框，获取提示词
prompt = st.chat_input("请输入您的问题", key="chat_input")

# 输出提示词
if prompt:
    with st.chat_message("user", avatar="💙"):


        st.write(prompt)
        print("调用大模型，提示词：", prompt)
        #保存提示词，即你发出的问题
        st.session_state['messages'].append({"role": "user", "content": prompt})

    # 调用ai大模型
    response = client.chat.completions.create(
        model="deepseek-flash",
        messages=[
            {"role": "system",
             "content": system_prompt % (st.session_state["nick_name"], st.session_state["character"])},
            *st.session_state["messages"]
        ],
        stream=True,
        reasoning_effort="high",
        extra_body={"thinking": {"type": "enabled"}}
    )

    ai_word = ""
    response_message = st.empty()  # 创建一个空组件，用于显示大模型的回复
    for chunk in response:
        if chunk.choices[0].delta.content is not None:
            content = chunk.choices[0].delta.content
            ai_word += content
            with response_message.chat_message("AI", avatar="❤️"):
                st.write(ai_word)
    #把大模型回复的内容保存起来
    st.session_state["messages"].append({"role": "system", "content": ai_word})
#终端运行 run streamlit run app.py
