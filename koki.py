# ==============================================================================
# 0. REQUIRED LIBRARIES & DEPENDENCIES
# ==============================================================================
# Core web framework and image processing utilities
import streamlit as st
from PIL import Image

# Google GenAI SDK for multimodal vision inference
from google import genai

# Custom prompt builder functions for recipe customization
from prompt_function import (
    prompt_for_dominant_flavors,
    prompt_for_cook_method,
    prompt_for_extra_ingredients,
    prompt_for_healthier_food,
    prompt_for_recipe_type
)

# LangChain and LangSmith integrations for ReAct agent, tools, and memory
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.agents import AgentExecutor, create_react_agent
from langchain_community.tools import DuckDuckGoSearchRun
from langchain.memory import ConversationSummaryMemory
from langsmith import Client as LangSmithClient
from langchain import hub


# ==============================================================================
# 1. STATE MANAGEMENT & RESET CALLBACK FUNCTIONS
# ==============================================================================
# Reset detected ingredients and generated recipe outputs
def reset_state():
    st.session_state["ingredients_list"] = ""
    st.session_state["generated_recipe"] = "" 

# Reset state upon camera input change and increment uploader key to clear file uploader
def reset_state_camera():
    st.session_state["ingredients_list"] = ""
    st.session_state["generated_recipe"] = "" 

    this_key = f"camera_input_{st.session_state['camera_key']}"
    if st.session_state.get(this_key) is not None:
        st.session_state["uploader_key"] += 1

# Reset state upon file upload change and increment camera key to clear camera input
def reset_state_upload():
    st.session_state["ingredients_list"] = ""
    st.session_state["generated_recipe"] = "" 

    this_key = f"image_uploader_{st.session_state['uploader_key']}"
    if st.session_state.get(this_key) is not None:
        st.session_state["camera_key"] += 1

# Perform a hard reset on ingredients, media inputs, and chat history
def reset_ingredients_function():
    st.session_state["ingredients_list"] = ""
    st.session_state["uploader_key"] += 1
    st.session_state["camera_key"] += 1
    reset_chat_function()

# Perform a soft reset on the LangChain agent and conversation history
def reset_chat_function():
    st.session_state.pop("agent_executor", None)
    st.session_state.pop("agent_brain", None)
    
    st.session_state["generated_recipe"] = ""
    st.session_state["messages"] = []


# ==============================================================================
# 2. SESSION STATE INITIALIZATION
# ==============================================================================
# Initialize default session state keys if not already present
if "api_key" not in st.session_state:
    st.session_state["api_key"] = ""
if "uploader_key" not in st.session_state:
    st.session_state["uploader_key"] = 0
if "camera_key" not in st.session_state:
    st.session_state["camera_key"] = 0
if "ingredients_list" not in st.session_state:
    st.session_state["ingredients_list"] = ""
if "generated_recipe" not in st.session_state:
    st.session_state["generated_recipe"] = ""


# ==============================================================================
# 3. PAGE CONFIGURATION & NAVIGATION LAYOUT
# ==============================================================================
# Configure page metadata, main title, and primary navigation tabs
st.set_page_config(page_title="Chef AI", page_icon="👨‍🍳")
st.title("👨‍🍳 AI Recipe Generator")

detect, generate, guide, faq = st.tabs([
    "1. 🔍 Detect Ingredients", 
    "2. 🍳 Generate Recipe", 
    "3. 📖 How to Use",
    "4. ❓ FAQ & Info"
])


# ==============================================================================
# 4. SIDEBAR CONTROLS & GLOBAL SETTINGS
# ==============================================================================
with st.sidebar:
    st.title("👨‍🍳 Navigation")

    st.divider()
    
    # Securely capture the Google Gemini API key
    google_api_key = st.text_input("Please input your API Key here first.", type="password", key="input_widget")
    st.session_state["api_key"] = google_api_key

    # Button to clear ingredients and media inputs (Hard Reset)
    st.button(
        label="🗑️ Clear Ingredients & Restart",
        help="Removes the current list of ingredients and allows you to scan a new image.",
        on_click=reset_ingredients_function
    )

    # Button to clear chat history while preserving ingredients (Soft Reset)
    st.button(
        label="🔄 Start New Recipe Chat",
        help="Clears the conversation history but KEEPS your current ingredients list.",
        on_click=reset_chat_function
    )

    st.divider()
    
    # Language selector for AI-generated outputs
    languages = st.radio(
        "🌐 Select Output Language / Pilih Bahasa",
        ["English", "Indonesian"],
        captions=[
            "International standard format (Global) 🌍",
            "Versi Bahasa Indonesia, lebih melokal 🇮🇩"
        ],
        on_change=reset_state
    )


# ==============================================================================
# 5. VISION CLIENT & PROMPT INITIALIZATION
# ==============================================================================
# Initialize Google GenAI client and vision prompt when API key is provided
if st.session_state["api_key"]:
    prompt = f"""
    Identify all food ingredients visible in this image. 
    Output the result **ONLY** as a bulleted list. 
    Do not include any introductory text, explanations, or concluding remarks.
    Make your answer strictly in {languages} Languages.
    """
    model_id = 'gemini-2.5-flash'

    client = genai.Client(api_key=st.session_state["api_key"])
else:
    st.warning("Please input your API Key first.")


# ==============================================================================
# 6. TAB 1: INGREDIENT DETECTION (VISION PIPELINE)
# ==============================================================================
with detect:
    # File uploader widget for local image input
    upload_img = st.file_uploader(
        label="Upload Your Image Here",
        type=["jpg", "jpeg", "png", "webp"],
        on_change=reset_state_upload,
        key=f"image_uploader_{st.session_state['uploader_key']}"
    )

    st.markdown("---")
    st.write("📸 **Or snap a photo directly:**")
    
    # Camera toggle and capture widget
    enable = st.checkbox("Enable Camera / Buka Kamera")
    picture = st.camera_input(
        "Take a picture",
        disabled=not enable,
        on_change=reset_state_camera,
        key=f"camera_input_{st.session_state['camera_key']}"
    )

    # Determine the active image source
    final_img = None
    if upload_img is not None:
        final_img = upload_img
    if picture is not None:
        final_img = picture

    # Display the image and execute ingredient detection upon button click
    if final_img is not None:
        img = Image.open(final_img)
        st.image(final_img)

        if st.button("🔍 Detect Ingredients"):
            with st.spinner("Scanning your fridge...", show_time=True):
                try:
                    response = client.models.generate_content(
                        model=model_id,
                        contents=[img, prompt]
                    )

                    st.session_state["ingredients_list"] = response.text
                except Exception as e:
                    # Convert exception to string for conditional error routing
                    error_message = str(e)
                    
                    # Handle API quota and rate limit errors (HTTP 429)
                    if "429" in error_message or "Quota exceeded" in error_message:
                        st.error("🚨 **Oops! API Quota Exceeded**")
                        st.warning(
                            """
                            **Explanation:** You have reached the free usage limit for the Google Gemini API.
                            
                            **Solutions:**
                            1. Wait for a few minutes (it might be a minute-rate limit).
                            2. Try again tomorrow (if it's a daily limit).
                            """
                        )
                    
                    # Handle invalid API key errors (HTTP 400/403)
                    elif "API key not valid" in error_message:
                        st.error("🔑 **Invalid API Key**")
                        st.info("Please ensure you have entered the correct API Key in the sidebar.")

                    # Handle all other unexpected technical errors
                    else:
                        st.error("⚠️ **Technical Error Occurred**")
                        st.write(f"Error Details: `{error_message}`")
            
            # Warn user if no ingredients were returned
            if not st.session_state["ingredients_list"]:
                st.warning("No ingredients detected.")

        # Render detected ingredients and provide manual editing capability
        if st.session_state["ingredients_list"]:
            ingredients_list = st.session_state["ingredients_list"]
            
            st.success("✨ Ingredients successfully identified! Ready to cook?")

            ingredients_list = st.session_state["ingredients_list"]
            
            st.markdown("### 🛒 Your Ingredients List:")
            st.markdown(ingredients_list)

            # Collapsible editor for manual ingredient corrections
            with st.expander("✏️ Need corrections? Click here to Edit"):
                edited_text = st.text_area(
                    label="Modify the list below:",
                    value=st.session_state["ingredients_list"],
                    height=300,
                    help="You can fix typos, add missing items, or remove wrong ingredients here."
                )

                # Persist manual edits and refresh UI
                if st.button("✅ Save Changes"):
                    st.session_state["ingredients_list"] = edited_text
                    st.rerun()

    else:
        st.info("👋 Hey there! Upload an image above to let the AI analyze it.", icon="ℹ️")


# ==============================================================================
# 7. TAB 2: RECIPE GENERATION & INTERACTIVE AGENT CHAT
# ==============================================================================
with generate:
    # Display current ingredients list or prompt user to scan first
    st.markdown("### 🛒 Your Ingredients List:")
    if st.session_state["ingredients_list"] == "":
        st.warning("There is no ingredients. Please upload an image first at **Detect Ingredients**")
    else: 
        st.markdown(st.session_state["ingredients_list"])

    st.divider()

    current_ingredients = st.session_state["ingredients_list"]

    # --------------------------------------------------------------------------
    # RECIPE PREFERENCES CONFIGURATION
    # --------------------------------------------------------------------------
    # 1. Dominant Flavor (Multiselect) - allows combining multiple taste profiles
    dominant_flavors = st.multiselect(
        label="What is your preferred taste profile?",
        options=[
            "Savory", 
            "Spicy", 
            "Sweet", 
            "Sour", 
            "Umami", 
            "Salty", 
            "Bitter"
        ],
        placeholder="Select one or more flavors (e.g., Savory, Spicy)",
        default=["Spicy"]
    )
    output_of_dominant_flavors = prompt_for_dominant_flavors(dominant_flavors)

    # 2. Cooking Method (Selectbox) - defines preparation technique
    cook_method = st.selectbox(
        label="How would you like your meal prepared?",
        options=[
            "Surprise Me (Any Method)",
            "Fry (Deep/Pan)",
            "Sauté / Stir-fry",
            "Boil / Soup",
            "Steam",
            "Bake / Roast",
            "Grill / BBQ",
            "Raw / Salad"
        ]
    )
    output_of_cook_method = prompt_for_cook_method(cook_method)

    # 3. Extra Ingredients Permission (Checkbox) - controls strictness of ingredient usage
    allow_extra_ingredients = st.checkbox(
        label="Allow AI to suggest extra ingredients?",
        value=False,
        help="Check this if you are willing to buy or add ingredients that are not visible in your input."
    )
    output_of_extra_ingredients = prompt_for_extra_ingredients(allow_extra_ingredients)

    # 4. Healthy Mode (Checkbox) - prioritizes low-calorie methods and substitutions
    is_healthy = st.checkbox(
        label="Prioritize healthy options?",
        value=False,
        help="If checked, the AI will suggest low-calorie methods and healthier ingredient substitutions."
    )
    output_of_healthier_food = prompt_for_healthier_food(is_healthy)

    # Assemble the system prefix prompt based on user preferences
    prefix_prompt = prompt_for_recipe_type(
        languages, 
        current_ingredients,
        output_of_cook_method,
        output_of_dominant_flavors,
        output_of_healthier_food,
        output_of_extra_ingredients
    )

    # --------------------------------------------------------------------------
    # LANGCHAIN REACT AGENT INITIALIZATION & RE-CONFIGURATION
    # --------------------------------------------------------------------------
    # Reinitialize the agent if it does not exist or if any configuration parameter changed
    if ("agent_executor" not in st.session_state) \
        or (getattr(st.session_state, "_last_key", None) != st.session_state["api_key"]) \
        or (getattr(st.session_state, "_last_lan", None) != languages) \
        or (getattr(st.session_state, "_last_flavors", None) != dominant_flavors) \
        or (getattr(st.session_state, "_last_method", None) != cook_method) \
        or (getattr(st.session_state, "_last_extra", None) != allow_extra_ingredients) \
        or (getattr(st.session_state, "_last_healthy", None) != is_healthy):

        try:
            # Initialize the Google Gemini LLM
            llm = ChatGoogleGenerativeAI(
                model="gemini-2.5-flash",
                google_api_key=st.session_state["api_key"],
                temperature=0.7,
                verbose=True
            )
            
            # Configure external search tools for the agent
            tools = [DuckDuckGoSearchRun(name='Search')]
            
            # Pull the standard ReAct chat prompt template from LangSmith Hub
            prompt_agent = LangSmithClient().pull_prompt(
                "hwchase17/react-chat", 
                dangerously_pull_public_prompt=True
            )
            
            # Prepend custom persona and recipe constraints to the agent template
            prompt_agent.template = prefix_prompt + "\n\n" + prompt_agent.template

            # Create the ReAct agent reasoning core
            st.session_state.agent_brain = create_react_agent(
                llm,
                tools=tools, 
                prompt=prompt_agent
            )
            
            # Create the agent executor with conversation summary memory
            st.session_state.agent_executor = AgentExecutor(
                agent=st.session_state.agent_brain,
                tools=tools,
                memory=ConversationSummaryMemory(llm=llm, memory_key="chat_history", return_messages=True),
                handle_parsing_errors=True
            )

            # Cache current configuration values to detect future changes
            st.session_state._last_key = st.session_state["api_key"]
            st.session_state._last_lan = languages
            st.session_state._last_flavors = dominant_flavors
            st.session_state._last_method = cook_method
            st.session_state._last_extra = allow_extra_ingredients
            st.session_state._last_healthy = is_healthy

            # Clear chat history on configuration change to maintain consistency
            st.session_state.pop("messages", None)
            
        except Exception as e:
            error_message = str(e)
            
            # Handle API quota and rate limit errors
            if "429" in error_message or "Quota exceeded" in error_message:
                st.error("🚨 **Oops! API Quota Exceeded**")
                st.warning(
                    """
                    **Explanation:** You have reached the free usage limit for the Google Gemini API.
                    
                    **Solutions:**
                    1. Wait for a few minutes.
                    2. Try again tomorrow.
                    """
                )
            
            # Handle invalid API key errors
            elif "API key not valid" in error_message:
                st.error("🔑 **Invalid API Key**")
                st.info("Please ensure you have entered the correct API Key in the sidebar.")

            # Handle all other initialization errors
            else:
                st.error("⚠️ **System Error Occurred**")
                st.write(f"Error Details: `{error_message}`")
            
            # Halt execution if agent initialization fails
            st.stop()

    st.divider()

    # --------------------------------------------------------------------------
    # CONVERSATION HISTORY & INTERACTIVE CHAT INTERFACE
    # --------------------------------------------------------------------------
    if "messages" not in st.session_state:
        st.session_state.messages = []

    # Collapsible archive for past conversation messages
    with st.expander("🕒 Conversation History"):
        if st.session_state.messages:
            for msg in st.session_state.messages:
                with st.chat_message(msg["role"]):
                    st.markdown(msg["content"])
        else:
            st.info("There are no previous messages or conversation history available to display at this moment.")

    # Guard clause requiring detected ingredients before chatting
    if st.session_state["ingredients_list"] == "":
        st.warning("There is no ingredients. Please upload an image first at **Detect Ingredients**")
    else:
        prompt = st.chat_input("What you want to cook today?")

        if prompt:
            # Append and render the user's message
            st.session_state.messages.append({"role": "human", "content": prompt})
            with st.chat_message("human"):
                st.markdown(prompt)

                # Invoke the agent within a live status container
                with st.status("👨‍🍳 Chef is crafting your recipe...", expanded=False) as status:
                    try:
                        response = st.session_state.agent_executor.invoke({"input": prompt})
                        
                        if "output" in response and len(response["output"]) > 0:
                            answer = response['output']
                            st.session_state["generated_recipe"] = response['output']
                            
                            status.update(label="✅ Recipe Ready to Serve!", state="complete", expanded=False)
                        else:
                            answer = "I'm sorry, I couldn't generate a response."
                            status.update(label="❌ Failed to generate", state="error")

                    except Exception as e:
                        error_message = str(e)

                        # Handle API quota and rate limit errors
                        if "429" in error_message or "Quota exceeded" in error_message:
                            answer = """🚨 **Oops! API Quota Exceeded**

                            **Explanation:** You have reached the free usage limit for the Google Gemini API.
                            
                            **Solutions:**
                            1. Wait for a few minutes.
                            2. Try again tomorrow.
                            """
                            status.update(label="⏳ Quota Exceeded", state="error")
                        
                        # Handle invalid API key errors
                        elif "API key not valid" in error_message:
                            answer = "🔑 **Invalid API Key**\nPlease ensure you have entered the correct API Key in the sidebar."
                            status.update(label="❌ Invalid Key", state="error")

                        # Handle all other runtime errors
                        else:
                            answer = f"⚠️ **Technical Error Occurred**\nError Details: `{error_message}`"
                            status.update(label="⚠️ Error Occurred", state="error")

            # Render the assistant's response and append to history
            with st.chat_message("ai"):
                st.markdown(answer)
            
            st.session_state.messages.append({"role": "ai", "content": answer})

    # Render download button when a recipe has been generated
    if st.session_state["generated_recipe"]:
        st.download_button(
            label="Download Recipe as Txt",
            data=st.session_state["generated_recipe"],
            file_name="recipe.txt",
            on_click="ignore",
            type="primary",
            icon=":material/description:",
            help="Export this recipe with full markdown formatting."
        )


# ==============================================================================
# 8. TAB 3: USER GUIDE & INSTRUCTIONS
# ==============================================================================
with guide:
    st.header("📖 How to use Chef AI")
    st.markdown("""
    Welcome to your personal AI Chef! Follow these simple steps to cook something amazing:

    ### **Step 1: Activate the Chef (API Key)** 🔑
    1.  Look at the **Sidebar** on the left 👈.
    2.  Paste your **Google Gemini API Key** into the input box.
    3.  *Note: The AI cannot see or think without this key!*

    ---

    ### **Step 2: Scan Your Ingredients (Tab 1)** 📸
    1.  Go to the **'🔍 Detect Ingredients'** tab.
    2.  **Upload an image** of your fridge/pantry OR **Take a photo** directly.
    3.  Click **'🔍 Detect Ingredients'**.
    4.  The AI will list what it sees. You can **Edit** the list if something is wrong or missing.
    
    ---

    ### **Step 3: Configure Your Meal (Tab 2)** ⚙️
    1.  Switch to the **'🍳 Generate Recipe'** tab.
    2.  Wait for the **Settings** to appear (detected ingredients must exist first).
    3.  **Customize your preferences**:
      - **Language:** Choose Indonesian or English.
      - **Taste:** Sweet, Spicy, Savory?
      - **Method:** Fry, Boil, Steam?
      - **Diet:** Healthy mode?

    ---

    ### **Step 4: Chat with the Chef** 💬
    1.  Type what you want to cook in the **Chat Box** (e.g., *"Make something spicy with the chicken"*).
    2.  The AI Chef will analyze your request and generate a **Custom Recipe** just for you.
    3.  Enjoy your meal! 🍽️

    ---

    ### **Step 5: Review Past Recipes** 🕒
    1.  Need to see a recipe you made earlier?
    2.  Open the **'🕒 Conversation History'** expander above the chat.
    3.  Your **old chats** are archived there automatically, keeping your main screen clean for the **current dish**!
    """)

    st.info("💡 **Tip:** You can ask the Chef to modify the recipe! Just type: *'Too much salt, make it healthier'* or *'Change chicken to tofu'*.")


# ==============================================================================
# 9. TAB 4: FREQUENTLY ASKED QUESTIONS & TECH TRIVIA
# ==============================================================================
with faq:
    st.header("🤖 Tech Trivia & FAQ")
    st.write("Curious about how this AI Chef works? Here are the answers!")

    # Bordered card container for structured FAQ items
    with st.container(border=True):
        
        # Q1: API Key explanation
        with st.expander("🔑 What is an Google API Key?"):
            st.markdown("""
            Think of the **API Key** as a **Digital Ticket** or Password. 
            
            - **The Brain:** The AI (Google Gemini) lives in the cloud (Google's servers).
            - **The Connection:** To let this app talk to that powerful brain, it needs permission.
            - **The Key:** Your API Key validates that permission. Without it, the "Chef" has no brain!
            """)

        # Q2: Model selection rationale
        with st.expander("🧠 Why do we use Google Gemini?"):
            st.markdown("""
            **Google Gemini** is one of the smartest AI models available today. 
            It is 'Multimodal', meaning it can see images (your food photos) and understand text (your chat) simultaneously. 
            That's why it's perfect for identifying ingredients and writing recipes!
            """)

        # Q3: API key privacy and security
        with st.expander("🛡️ Is my API Key safe?"):
            st.markdown("""
            **Yes.** * This app runs locally or in your browser session.
            - Your key is used **only** to communicate with Google to generate your specific request.
            - It is **not saved** permanently in any database by this app. Once you refresh the page, it's gone.
            """)

        # Q4: API quota limits
        with st.expander("⚠️ Why did I get a 'Quota Exceeded' error?"):
            st.markdown("""
            Google provides a **Free Tier** for developers, but it has limits (e.g., a certain number of requests per day).
            If you see this error, it means you've used up your free "tokens" for the day. 
            - **Solution:** Wait for a while, or try again tomorrow!
            """)

        # Q5: Global API key warning behavior
        with st.expander("⚠️ Why do I see the 'Please input your API Key' warning everywhere?"):
            st.markdown("""
            **It is a Global Reminder.** * Without the API Key, the AI is effectively "offline" or "brainless."
            - We show this warning on every tab to prevent you from trying to upload photos or chat, only to get an error later.
            - **Good News:** As soon as you paste your key in the Sidebar, this warning will **disappear instantly** from all pages!
            """)

        # Q6: Vision accuracy and manual editing
        with st.expander("🍎 Why did the AI miss some of my ingredients?"):
            st.markdown("""
            **The AI's vision depends on image quality.** * If the photo is dark, blurry, or too cluttered, the AI might miss items.
            - **Tip:** Try to spread out your ingredients on a clear surface and take a well-lit photo.
            - **Solution:** You can always manually add missing items in the text area inside Tab 1!
            """)

        # Q7: Pantry staples assumption
        with st.expander("🧂 Why does the recipe include ingredients I didn't scan?"):
            st.markdown("""
            **The AI assumes you have 'Pantry Staples'.**
            - Even if you only scan a Chicken, the AI knows you can't cook it without basic items like **Oil, Salt, Pepper, or Water**.
            - It adds these automatically to make the recipe tasty and cookable.
            - **Control:** If you want strictly ONLY what you scanned, you can uncheck the **'Allow extra ingredients?'** option or tell the Chef in the chat: *"Don't add extra ingredients."*
            """)

        # Q8: Food safety disclaimer
        with st.expander("🚑 Can I trust these recipes 100%?"):
            st.markdown("""
            **Use your Chef's Intuition!** * AI is creative but not perfect. It might occasionally suggest weird combinations or incorrect cooking times.
            - **Safety First:** Always ensure meat is cooked thoroughly, regardless of what the steps say. 
            - If a step seems dangerous or wrong, trust your gut (and taste buds) over the AI.
            """)

        # Q9: Session state persistence
        with st.expander("🔄 Why did my chat/recipe disappear when I refreshed?"):
            st.markdown("""
            **This app runs on 'Session State'.**
            - This means the app's memory lives only as long as the tab is open.
            - If you hit **Refresh (F5)**, the app restarts from scratch, and the memory is wiped clean to protect your privacy.
            - **Tip:** Copy-paste your favorite recipes to a notepad before closing the tab or download it!
            """)

        # Q10: Custom dietary restrictions
        with st.expander("🥦 How do I request specific diets (Keto, Vegan, Halal)?"):
            st.markdown("""
            **You have two easy ways:**
            1.  **Use the Settings:** Check the 'Healthy Options' box if you want a generally lighter meal.
            2.  **Tell the Chat (Best Way):** Just type your specific needs directly! 
              - *Example:* "Make this recipe Halal."
              - *Example:* "I am on a Keto diet, no sugar please."
            """)

        # Q11: Conversation history archive behavior
        with st.expander("🕒 Why is the 'Conversation History' empty / How does it work?"):
            st.markdown("""
            **It acts as an archive for PAST dialogues only:**
            1.  **Latest Chat stays in the Main Area:** The recipe you are discussing *right now* stays in the active chat interface.
            2.  **How it updates:** The Conversation History only saves dialogues *before* the current one. For example, Recipe 1 moves to the History only when you ask about Recipe 2.
            3.  **Purpose:** To archive previous recipes, keeping the main view focused on your current cooking session.
            """)
            
    # Application footer note
    st.info("💡 **Fun Fact:** This application was built using **Python** and **Streamlit**!")
