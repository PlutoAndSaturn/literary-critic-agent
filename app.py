import streamlit as st
from openai import OpenAI

# ==========================================
# 1. 页面设置与 UI 初始化
# ==========================================
st.set_page_config(page_title="AI 文学批评沙盒", page_icon="📖", layout="wide")
st.title("🎭 AI 多智能体文学批评沙盒")
st.markdown("上传任意文学片段，观察两位拥有不同学术流派的 AI 评论家如何对其进行深度解剖与互相诘问。")

# 侧边栏配置 API Key
with st.sidebar:
    st.header("⚙️ 设置")
    api_key = st.text_input("请输入您的 SiliconFlow API Key:", type="password")
    st.markdown(
        "🎁 **获取方法**：\n1. 点击 [注册 SiliconFlow](https://cloud.siliconflow.cn/account/ak)\n2. 生成 API 密钥并粘贴到上方\n3. 本系统调用 Qwen2.5 开源模型，可直接使用")

    st.divider()
    critic_a_role = st.selectbox("Critic A (控方) 流派:",
                                 ["文本细读/形式主义", "精神分析派", "马克思主义批评", "新历史主义"])
    critic_b_role = st.selectbox("Critic B (辩方) 流派:",
                                 ["解构主义/怀疑论", "女性主义批评", "后殖民主义", "读者反应批评"])


if api_key:
    client = OpenAI(
        api_key=api_key,
        base_url="https://api.siliconflow.cn/v1"
    )


# ==========================================
# 2. 核心大模型调用函数
# ==========================================
def call_agent(role_prompt, user_prompt):
    response = client.chat.completions.create(
        model="Qwen/Qwen2.5-7B-Instruct",  # 核心修改：使用免费的 Qwen2.5 模型
        messages=[
            {"role": "system", "content": role_prompt},
            {"role": "user", "content": user_prompt}
        ],
        temperature=0.7
    )
    return response.choices[0].message.content


# ==========================================
# 3. 网页主界面与交互流 (四幕)
# ==========================================
text_input = st.text_area("📄 请在此粘贴文学文本片段（如莫里森的《宣叙调》段落）：", height=200)

if st.button("🚀 开始学术研讨", type="primary"):
    if not api_key:
        st.error("请先在左侧输入 API Key！")
        st.stop()
    if not text_input:
        st.warning("请提供用于分析的文学文本！")
        st.stop()

    st.divider()

    # 角色系统提示词设定
    sys_A = f"你是一位极其严谨的文学评论家，你的学术流派是：{critic_a_role}。你倾向于寻找文本中确凿的证据、深层的心理动机或阶级结构。你的回答需要富有学术深度且切中要害。"
    sys_B = f"你是一位极具批判性的文学评论家，你的学术流派是：{critic_b_role}。你倾向于解构文本的表面逻辑，寻找矛盾、偏见和视角的不可靠性。你的回答需要一针见血且富有颠覆性。"

    # --- 第一阶段：Critic B 提问，Critic A 回答 ---
    st.subheader("📌 第一幕：基础质询 (Foundation Q&A)")
    with st.spinner(f"Critic B ({critic_b_role}) 正在构思尖锐的基础问题..."):
        prompt_b_ask = f"阅读以下文本：\n\n{text_input}\n\n请针对文本的事实模糊性、角色动机或叙事漏洞，向另一位学者提出 3 个极具挑战性的基础问题。"
        b_questions = call_agent(sys_B, prompt_b_ask)

    with st.chat_message("user", avatar="🕵️‍♀️"):
        st.markdown(f"**Critic B ({critic_b_role})**:\n\n{b_questions}")

    with st.spinner(f"Critic A ({critic_a_role}) 正在解答..."):
        prompt_a_answer = f"阅读以下文本：\n\n{text_input}\n\n另一位学者提出了以下问题：\n{b_questions}\n\n请运用你的学术视角逐一进行严密的解答。"
        a_answers = call_agent(sys_A, prompt_a_answer)

    with st.chat_message("assistant", avatar="🧐"):
        st.markdown(f"**Critic A ({critic_a_role})**:\n\n{a_answers}")

    # --- 第二阶段：Critic A 反问，Critic B 回答 ---
    st.divider()
    st.subheader("⚔️ 第二幕：反向诘问 (Counter-Interrogation)")
    with st.spinner(f"Critic A ({critic_a_role}) 正在寻找对方的逻辑漏洞..."):
        prompt_a_ask = f"基于你刚才的回答和对方的提问思路，请指出对方视角的盲区，并提出 2 个尖锐的反问逼对方表态。"
        a_counter = call_agent(sys_A, prompt_a_ask)

    with st.chat_message("assistant", avatar="🧐"):
        st.markdown(f"**Critic A ({critic_a_role})**:\n\n{a_counter}")

    with st.spinner(f"Critic B ({critic_b_role}) 正在防御并反击..."):
        prompt_b_answer = f"阅读以下文本：\n\n{text_input}\n\n对方提出了以下反问：\n{a_counter}\n\n请运用你的学术视角进行强力反驳。"
        b_counter_answers = call_agent(sys_B, prompt_b_answer)

    with st.chat_message("user", avatar="🕵️‍♀️"):
        st.markdown(f"**Critic B ({critic_b_role})**:\n\n{b_counter_answers}")

    # --- 第三阶段：终局自由辩论 ---
    st.divider()
    st.subheader("🔥 第三幕：终局自由辩论 (Free Debate)")

    history_A = f"前文总结：对方的反驳是：\n{b_counter_answers}\n"
    history_B = ""

    # 循环两轮自由对抗
    for i in range(2):
        with st.spinner(f"自由辩论 第 {i + 1} 轮 - Critic A 发言..."):
            round_a = call_agent(sys_A,
                                 f"基于目前的辩论局势，结合文本：\n{text_input}\n针对对方的最新论点发起致命一击，揭露其核心逻辑谬误。字数控制在200字以内。\n{history_A}")
            with st.chat_message("assistant", avatar="🧐"):
                st.markdown(f"**Critic A ({critic_a_role})**:\n\n{round_a}")
            history_B = f"对方刚刚说：\n{round_a}\n"

        with st.spinner(f"自由辩论 第 {i + 1} 轮 - Critic B 发言..."):
            round_b = call_agent(sys_B,
                                 f"基于目前的辩论局势，结合文本：\n{text_input}\n彻底解构对方的最新论点，指出其视角的局限性。字数控制在200字以内。\n{history_B}")
            with st.chat_message("user", avatar="🕵️‍♀️"):
                st.markdown(f"**Critic B ({critic_b_role})**:\n\n{round_b}")
            history_A = f"对方刚刚说：\n{round_b}\n"

    st.success("🎉 学术研讨结束！两位 AI 评论家的思想碰撞已完成，您可以更换文本或流派再次尝试。")