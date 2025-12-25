import gradio as gr
import os
import requests


GROQ_API_KEY = os.environ.get("GROQ_API_KEY")
GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"
MODEL_NAME = "llama-3.1-8b-instant" 


def get_complexity_instruction(level):
    """Returns a prompt instruction based on the 1-10 slider."""
    if level <= 3:
        return "Keep the explanation short, simple, and easy to understand (ELI5 style). Avoid jargon."
    elif level <= 7:
        return "Provide a balanced, standard explanation with practical advice. Moderate detail."
    else:
        return "Provide a highly detailed, comprehensive, and scientifically grounded explanation. Cite potential mechanisms if applicable."

def query_groq(message, chat_history, focus_area, complexity):
    
    system_prompt = "You are a knowledgeable, empathetic, and professional General Health Assistant."
    
   
    system_prompt += "\nSAFETY: You are an AI, NOT a doctor. Do NOT provide medical diagnoses. If symptoms are severe, tell the user to see a doctor."
    
   
    if focus_area != "General Wellness":
        system_prompt += f"\nFOCUS: Please answer strictly within the context of {focus_area}."
        
 
    complexity_prompt = get_complexity_instruction(complexity)
    system_prompt += f"\nDETAIL LEVEL ({complexity}/10): {complexity_prompt}"

    headers = {
        "Authorization": f"Bearer {GROQ_API_KEY}",
        "Content-Type": "application/json"
    }
    
   
    messages = [{"role": "system", "content": system_prompt}]
    
    
    for user_msg, bot_msg in chat_history:
        messages.append({"role": "user", "content": str(user_msg)})
        messages.append({"role": "assistant", "content": str(bot_msg)})
        
    messages.append({"role": "user", "content": message})
    
    payload = {
        "model": MODEL_NAME,
        "messages": messages,
        "temperature": 0.7 
    }

    try:
        response = requests.post(GROQ_API_URL, headers=headers, json=payload)
        response.raise_for_status() 
        return response.json()["choices"][0]["message"]["content"]
    except Exception as e:
        return f"Error: {str(e)}"

def respond(message, chat_history, focus_area, complexity):
   
    bot_reply = query_groq(message, chat_history, focus_area, complexity)
    
    chat_history.append((message, bot_reply))
    
    return "", chat_history




theme = gr.themes.Ocean(
    primary_hue="emerald",
    neutral_hue="slate",
).set(
    body_background_fill="*neutral_50",
    block_background_fill="white"
)

with gr.Blocks(theme=theme, title="HealthAI Assistant") as demo:
    

    with gr.Row():
        with gr.Column(scale=1):
            gr.Markdown("# 🏥 HealthAI")
        with gr.Column(scale=4):
            gr.Markdown("### Your Intelligent Companion for Wellness & Nutrition")
    
    gr.Markdown("---")

   
    with gr.Row():
        
        
        with gr.Column(scale=1, variant="panel"):
            gr.Markdown("### ⚙️ Settings")
            
           
            focus_dropdown = gr.Dropdown(
                choices=["General Wellness", "Nutrition & Diet", "Fitness & Exercise", "Mental Well-being", "Sleep Hygiene"],
                value="General Wellness",
                label="Topic Focus",
                info="What should we talk about?"
            )
            
            
            complexity_slider = gr.Slider(
                minimum=1, 
                maximum=10, 
                value=5, 
                step=1, 
                label="Explanation Depth (1-10)",
                info="1 = Simple/Short, 10 = Detailed/Scientific"
            )
            
          
            gr.Markdown("### 💡 Tips")
            gr.Markdown("* **Level 1-3:** Quick summaries.\n* **Level 8-10:** Deep science & details.")

        
        with gr.Column(scale=3):
            
            chatbot = gr.Chatbot(
                height=500, 
                label="Conversation",
                bubble_full_width=False, 
                avatar_images=(None, "https://cdn-icons-png.flaticon.com/512/4712/4712009.png")
            )
            
           
            with gr.Row():
                msg = gr.Textbox(
                    label="Your Question", 
                    placeholder="Type here (e.g., How do I improve my sleep?)...",
                    scale=4,
                    lines=2
                )
                submit_btn = gr.Button("Send ➤", variant="primary", scale=1)
            
           
            with gr.Row():
                clear = gr.Button("🗑️ Clear Chat", variant="secondary")

    # --- DISCLAIMER FOOTER ---
    with gr.Row():
        gr.Markdown(
            """
            <div style="background-color: #fee2e2; padding: 10px; border-radius: 5px; border: 1px solid #ef4444; color: #b91c1c;">
                <strong>⚠️ IMPORTANT DISCLAIMER:</strong> This is an AI assistant, not a medical doctor. 
                Information provided is for educational purposes only and should not be taken as medical advice. 
                Always consult a healthcare professional for diagnoses or if you are experiencing symptoms.
            </div>
            """
        )

    
    state = gr.State([])

   
    msg.submit(respond, [msg, state, focus_dropdown, complexity_slider], [msg, chatbot])
    submit_btn.click(respond, [msg, state, focus_dropdown, complexity_slider], [msg, chatbot])
    
    
    clear.click(lambda: ([], []), None, [chatbot, state])

if __name__ == "__main__":
    demo.launch()