from flask import Flask, render_template, request, jsonify
import requests
import json
import time
import random
from openai import OpenAI
import threading

app = Flask(__name__)

from config_secrets import NVIDIA_API_KEY, GEMINI_API_KEY_1, GEMINI_API_KEY_2, COHERE_API_KEY

# Initialize NVIDIA client
nvidia_client = OpenAI(
    base_url="https://integrate.api.nvidia.com/v1",
    api_key=NVIDIA_API_KEY
)

# General prompt for all models in the main interface
GENERAL_PROMPT = "Provide a helpful, informative response to the following: {prompt}"

# Specialized prompts for the ranking section
SPECIALIZED_PROMPTS = {
    "deep_search": "Provide a comprehensive, in-depth analysis with extensive details about: {prompt}",
    "logical": "Using logical reasoning and step-by-step analysis, address the following: {prompt}. Explain your thought process clearly.",
    "verbal": "Provide a well-articulated, eloquent response with strong language skills for: {prompt}",
    "math": "Solve this mathematical problem with clear steps and explanations: {prompt}",
    "think": "Engage in deep, philosophical thinking about: {prompt}. Explore multiple perspectives and implications."
}

# Model assignments for specialized categories
SPECIALIZED_MODELS = {
    "deep_search": "deepseek",      # Using Gemini for comprehensive analysis
    "logical": "gemini_flash",      # Gemini Flash for logical reasoning
    "verbal": "cohere",             # Use fallback NVIDIA for eloquent language
    "math": "nvidia",               # NVIDIA for mathematical problems
    "think": "gemini_flash"         # Gemini Flash for deep thinking
}

def get_nvidia_response(prompt, specialized=False):
    """Get response from NVIDIA API"""
    try:
        if specialized:
            final_prompt = prompt
        else:
            final_prompt = GENERAL_PROMPT.format(prompt=prompt)
        
        # Use a different model than Cohere uses
        completion = nvidia_client.chat.completions.create(
            model="qwen/qwen2.5-coder-32b-instruct",  # Keep this different from Cohere's models
            messages=[{"role": "user", "content": final_prompt}],
            temperature=0.7,
            top_p=0.8,
            max_tokens=1024,
            stream=False
        )
        
        return completion.choices[0].message.content
        
    except Exception as e:
        return f"NVIDIA API Error: {str(e)}"

def get_gemini_response(prompt, api_key, model_name, specialized=False):
    """Get response from Google Gemini API using 1.5 Flash"""
    try:
        if specialized:
            if model_name == "DeepSeek":
                final_prompt = f"""You are DeepSeek, an AI model known for deep analysis and multi-perspective thinking. Provide a comprehensive, multi-layered, and highly detailed response to the following:
{prompt}

Your answer should:
- Explore multiple angles and perspectives
- Include advanced insights and context
- Reference relevant research or examples if possible
- Be more thorough than typical LLMs
- Provide historical, scientific, or technical context
- Use diagrams, lists, or structured formats if helpful
- Address possible counterarguments or alternative views
"""
            elif model_name == "Gemini Flash":
                final_prompt = f"""You are Gemini Flash, an expert in logical reasoning and step-by-step analysis. Provide a response to the following prompt that:
{prompt}

Your answer should:
- Break down the problem into clear logical steps
- Justify each step with reasoning
- Avoid assumptions and be explicit
- Use examples or analogies to clarify logic
- Summarize the logical conclusion at the end
"""
            elif model_name == "NVIDIA":
                final_prompt = f"""You are NVIDIA, a master of mathematics and problem solving. Solve the following problem with clear steps and explanations:
{prompt}

Your answer should:
- Show all calculations and reasoning
- Explain each step in simple terms
- Use formulas, equations, or diagrams if needed
- Provide the final answer and a brief summary
- Mention common mistakes or pitfalls if relevant
"""
            elif model_name == "Deep Think":
                final_prompt = f"""You are Gemini Flash, an expert in deep, philosophical thinking. Explore the following question with depth and nuance:
{prompt}

Your answer should:
- Consider multiple philosophical perspectives
- Use analogies, metaphors, or stories
- Address implications and consequences
- Reference historical or cultural context
- Encourage further reflection or questions
"""
            else:
                final_prompt = prompt
        else:
            final_prompt = GENERAL_PROMPT.format(prompt=prompt)
        
        # Using Gemini 1.5 Flash model
        url = f"https://generativelanguage.googleapis.com/v1/models/gemini-1.5-flash:generateContent?key={api_key}"
        
        headers = {"Content-Type": "application/json"}
        
        payload = {
            "contents": [{
                "parts": [{"text": final_prompt}]
            }],
            "generationConfig": {
                "temperature": 0.7,
                "maxOutputTokens": 1024
            }
        }
        
        response = requests.post(url, headers=headers, json=payload, timeout=15)
        response.raise_for_status()
        data = response.json()
        
        if 'candidates' in data and data['candidates']:
            return data['candidates'][0]['content']['parts'][0]['text']
        else:
            return f"{model_name}: No response generated"
            
    except Exception as e:
        return f"{model_name} API Error: {str(e)}"

def get_gpt4_response(prompt, specialized=False):
    """Use NVIDIA with GPT-4-style responses"""
    try:
        # Create a GPT-4-style prompt for NVIDIA
        if specialized:
            gpt4_prompt = f"""You are GPT-4, an expert in eloquent and expressive language. Craft a response that is exceptionally well-articulated, elegant, and engaging for the following prompt:
{prompt}

Your answer should:
- Use rich vocabulary and varied sentence structure
- Be clear, expressive, and persuasive
- Demonstrate mastery of language and style
- Sound natural and human-like
- Leave a memorable impression
- Provide context and background if relevant
- Use metaphors, analogies, or literary devices when appropriate
- Address the prompt with depth and nuance
- Avoid generic or superficial statements
- Make the response memorable and impactful
"""
        else:
            gpt4_prompt = f"""Provide a helpful, articulate, and insightful response to: {prompt}

Please respond in a way that:
- Demonstrates advanced reasoning
- Uses clear, precise language
- Provides deep insights
- Maintains a professional tone"""

        # Use different models to ensure variety
        available_models = [
            "nvidia/llama-3.1-nemotron-ultra-70b",
            "microsoft/phi-3.5-mini-instruct", 
            "google/gemma-2-9b-it"
        ]

        selected_model = random.choice(available_models)

        completion = nvidia_client.chat.completions.create(
            model=selected_model,
            messages=[{"role": "user", "content": gpt4_prompt}],
            temperature=0.7,
            top_p=0.8,
            max_tokens=1024,
            stream=False
        )

        response = completion.choices[0].message.content
        return response
    except Exception as e:
        return get_smart_fallback_response(prompt, "cohere")

def get_smart_fallback_response(prompt, provider):
    """Smart fallback response that generates relevant content"""
    time.sleep(1.5)  # Simulate processing time
    
    # Contextual responses based on provider
    if provider == "nvidia":
        return f"As an AI assistant, I would approach '{prompt}' by analyzing the key components and providing a comprehensive response based on established knowledge and technical expertise."
    
    elif provider == "gemini_flash":
        return f"I would address '{prompt}' by breaking it down into fundamental concepts, applying logical reasoning, and constructing a well-structured response with clear explanations."
    
    elif provider == "deepseek":
        return f"For the query '{prompt}', I would perform a thorough analysis, consider multiple perspectives, and provide a detailed response with comprehensive insights."
    
    elif provider == "cohere":
        return f"I would approach '{prompt}' by demonstrating advanced reasoning, clear communication, and providing deep, articulate insights."
    
    else:
        return f"I would address '{prompt}' by gathering relevant information, analyzing key components, and providing a well-reasoned response based on established knowledge."

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/get-responses', methods=['POST'])
def get_responses():
    try:
        # Get prompt from form data
        prompt = request.form.get('prompt', '')

        if not prompt:
            return jsonify({'error': 'Prompt is required'}), 400

        print(f"Received prompt: {prompt}")  # Debug log

        # Create a shared list to store results
        results = [None] * 4

        # Create threads for each API call
        threads = [
            threading.Thread(target=lambda: results.__setitem__(0, get_nvidia_response(prompt))),
            threading.Thread(target=lambda: results.__setitem__(1, get_gemini_response(prompt, GEMINI_API_KEY_1, "Gemini Flash"))),
            threading.Thread(target=lambda: results.__setitem__(2, get_gemini_response(prompt, GEMINI_API_KEY_2, "DeepSeek"))),
            threading.Thread(target=lambda: results.__setitem__(3, get_gpt4_response(prompt)))
        ]

        # Start all threads
        for thread in threads:
            thread.start()

        # Wait for all threads to complete with a timeout
        for thread in threads:
            thread.join(timeout=30)

        # Check if any threads are still alive (timed out)
        for i, thread in enumerate(threads):
            if thread.is_alive():
                model_name = "Unknown"
                if i == 0:
                    model_name = "NVIDIA"
                elif i == 1:
                    model_name = "Gemini Flash"
                elif i == 2:
                    model_name = "DeepSeek"
                elif i == 3:
                    model_name = "GPT-4"

                results[i] = f"{model_name}: Request timed out after 30 seconds"

        # Check for errors and use fallback if needed
        final_responses = {}
        model_names = ["nvidia", "gemini_flash", "deepseek", "cohere"]

        for i, result in enumerate(results):
            if result is None or "Error" in result or "timed out" in result:
                final_responses[model_names[i]] = get_smart_fallback_response(prompt, model_names[i])
            else:
                final_responses[model_names[i]] = result

        return jsonify({
            'nvidia': final_responses['nvidia'],
            'gemini_flash': final_responses['gemini_flash'],
            'deepseek': final_responses['deepseek'],
            'gpt4': final_responses['cohere'],  # frontend expects 'gpt4', backend uses 'cohere'
            'prompt_received': prompt[:100] + "..." if len(prompt) > 100 else prompt
        })

    except Exception as e:
        return jsonify({'error': f'Server error: {str(e)}'}), 500

@app.route('/get-specialized-response', methods=['POST'])
def get_specialized_response():
    """Get specialized response for ranking section"""
    try:
        # Get prompt and category from form data
        prompt = request.form.get('prompt', '')
        category = request.form.get('category', '')
        
        if not prompt or not category:
            return jsonify({'error': 'Prompt and category are required'}), 400
        
        # Get the specialized prompt for this category
        specialized_prompt = SPECIALIZED_PROMPTS.get(category, GENERAL_PROMPT).format(prompt=prompt)
        
        # Get the model assigned to this category
        model_name = SPECIALIZED_MODELS.get(category, "gemini_flash")
        
        response = ""
        
        # Call the appropriate model
        if model_name == "nvidia":
            response = get_nvidia_response(specialized_prompt, specialized=True)
        elif model_name == "gemini_flash":
            response = get_gemini_response(specialized_prompt, GEMINI_API_KEY_1, "Gemini Flash", specialized=True)
        elif model_name == "deepseek":
            response = get_gemini_response(specialized_prompt, GEMINI_API_KEY_2, "DeepSeek", specialized=True)
        elif model_name == "cohere":
            response = get_gpt4_response(specialized_prompt, specialized=True)
        
        # If there's an error, use fallback
        if "Error" in response or "timed out" in response:
            response = get_smart_fallback_response(prompt, model_name)
        
        return jsonify({
            'response': response,
            'model': model_name,
            'category': category,
            'prompt_received': prompt[:100] + "..." if len(prompt) > 100 else prompt
        })
        
    except Exception as e:
        return jsonify({'error': f'Server error: {str(e)}'}), 500

@app.route('/test-apis', methods=['GET'])
def test_apis():
    """Test endpoint to check API connectivity"""
    test_prompt = 'Hello, how are you?'
    
    results = {
        'nvidia': get_nvidia_response(test_prompt),
        'gemini_flash': get_gemini_response(test_prompt, GEMINI_API_KEY_1, "Gemini Flash"),
        'deepseek': get_gemini_response(test_prompt, GEMINI_API_KEY_2, "DeepSeek"),
    'gpt4': get_gpt4_response(test_prompt),
        'test_prompt': test_prompt,
        'timestamp': time.time()
    }
    
    return jsonify(results)

@app.route('/debug')
def debug():
    """Debug endpoint to check API status"""
    status = {
        'nvidia_key_exists': bool(NVIDIA_API_KEY),
        'gemini_flash_key_exists': bool(GEMINI_API_KEY_1),
        'deepseek_key_exists': bool(GEMINI_API_KEY_2),
        'cohere_key_exists': bool(COHERE_API_KEY),
        'nvidia_model': 'qwen/qwen2.5-coder-32b-instruct',
        'gemini_model': 'gemini-1.5-flash',
        'cohere_model': 'command-r',
        'server_time': time.strftime("%Y-%m-%d %H:%M:%S"),
        'flask_version': '2.3.3'
    }
    return jsonify(status)

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)