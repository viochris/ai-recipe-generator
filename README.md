# 👨‍🍳 Chef AI: Your Personal Culinary Assistant

![Python](https://img.shields.io/badge/Python-3.9%2B-blue?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?logo=streamlit&logoColor=white)
![LangChain](https://img.shields.io/badge/LangChain-1C3C3C?logo=langchain&logoColor=white)
![Gemini](https://img.shields.io/badge/Google%20Gemini-8E75B2?logo=google&logoColor=white)
![DuckDuckGo](https://img.shields.io/badge/Search-DuckDuckGo-DE5833?logo=duckduckgo&logoColor=white)
![Pillow](https://img.shields.io/badge/Pillow-Image%20Processing-3776AB?logo=python&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green)
[![Live Demo](https://img.shields.io/badge/Live%20Demo-Streamlit-FF4B4B?logo=streamlit&logoColor=white)](https://ai-recipe-generator-6fajjxbnjpb2dcnqjvvvvy.streamlit.app/)

## 📌 Overview
**Chef AI** is an intelligent recipe generator that turns your available ingredients into delicious meals. Powered by **Google Gemini Vision** and **LangChain**, this application allows users to upload photos of their fridge or pantry, automatically detects ingredients, and generates tailored recipes based on specific dietary preferences, cooking methods, and flavor profiles.

Whether you are a beginner looking for a quick meal or a home cook wanting to try something new, Chef AI adapts to your needs using dynamic prompt engineering and agentic reasoning.

Under the hood, the app is a two-phase pipeline wrapped in a single Streamlit interface. Phase 1 uses Gemini's multimodal vision to read a photo and produce an *editable* ingredient list. Phase 2 feeds that list, together with the user's preferences, into a LangChain ReAct agent that writes the recipe and keeps chatting with you to refine it. The detected ingredient list and the recipes can be generated in both **English** and **Indonesian** (the buttons and labels of the app itself are written in English), and every recipe can be downloaded as a `.txt` file.

> 🔗 **Try it live:** [ai-recipe-generator on Streamlit Cloud](https://ai-recipe-generator-6fajjxbnjpb2dcnqjvvvvy.streamlit.app/). You will need your own Google Gemini API key.

### ✨ At a Glance
* 📸 **Photo to ingredients.** Upload an image or snap one with your camera, and Gemini Vision lists what it sees.
* ✏️ **Human in the loop.** The detected list is never final. You can edit, fix, or replace it before any recipe is generated.
* 🎛️ **Preference-driven recipes.** Flavor profile, cooking method, strict vs. flexible ingredient rules, and healthy mode all reshape the prompt.
* 💬 **Chat to refine.** Ask for tweaks like *"Make it spicier"* and the Chef remembers the context.
* 🌐 **Bilingual output.** Switch between English and Indonesian from the sidebar.

---

## ✨ Key Features

### 📸 Visual Ingredient Detection
Gone are the days of manual typing. Chef AI utilizes **Gemini's Multimodal capabilities** to analyze images of food. "Multimodal" means the model can understand more than one kind of input, here an image and a text instruction, in the same request.
* **Snap & Scan:** Upload an image or take a photo directly via the app.
* **Auto-Listing:** The AI identifies ingredients and lists them in a bulleted format.
* **Manual Override:** Users can edit the detected list to fix typos or add missing items.
* **Supported Formats:** `jpg`, `jpeg`, `png`, and `webp` uploads, plus live camera capture (the camera is opt-in through a checkbox, so it is never switched on by default).
* **Strict Output Format:** The detection prompt asks for a bulleted list only, with no introduction or closing remarks.

### 🧠 Adaptive Recipe Engine
The core of the application relies on a sophisticated **Dynamic Prompting System** that tailors the recipe to be direct and efficient based on user settings. "Dynamic" means the instructions sent to the AI are not fixed text. They are assembled again from the user's current choices every time the agent is built.
* **Smart Configuration:** Users can define specific parameters that the AI must follow:
    * **Flavor Profile:** (e.g., Savory, Spicy, Umami).
    * **Cooking Method:** (e.g., Stir-fry, Steam, "Surprise Me").
    * **Dietary Rules:** (e.g., Healthy/Low Calorie).
    * **Inventory Control:** Strict (use only what I have) vs. Flexible (allow shopping for extras).
* **Efficiency First:** The engine is optimized to generate clear, structured, and fast recipes (Ingredients + Instructions) without unnecessary fluff to save API quota and reduce latency.
* **Multi-Select Flavors:** Seven flavor profiles (Savory, Spicy, Sweet, Sour, Umami, Salty, Bitter) can be combined, for example *Sweet & Spicy*. Each one injects its own objective, key ingredients, technique, and balance rule into the prompt.
* **Eight Cooking Methods:** Surprise Me, Fry, Sauté / Stir-fry, Boil / Soup, Steam, Bake / Roast, Grill / BBQ, and Raw / Salad, each with method-specific guidance.
* **Modular Prompt Builders:** Every setting is handled by its own function in `prompt_function.py` (`prompt_for_dominant_flavors`, `prompt_for_cook_method`, `prompt_for_extra_ingredients`, and `prompt_for_healthier_food`), and a final builder (`prompt_for_recipe_type`) stitches them into one system prompt with strict language and output-format rules. A system prompt is the set of hidden instructions the model receives before the user's own message.
* **Strict Output Structure:** The final prompt tells the Chef to start directly with the recipe name, to skip any introduction or ingredient analysis, and to follow a fixed structure: recipe name, an ingredients list, and then the instruction steps.
* **Bilingual Recipes:** The prompt instructs the model to write all recipe headers and content in the selected language (English or Indonesian).

### 💬 Interactive Chef Chat
* **ReAct Agent:** Built with LangChain's `create_react_agent`, the Chef can reason through requests and even search the web (via DuckDuckGo) if needed. ReAct stands for "Reason and Act". The model alternates between thinking about what to do and using a tool when it needs one.
* **Open-Ended Requests:** The chat is not limited to "make me a recipe". Once an ingredient list exists, you can type whatever you need. For example, you may already know what you want to cook but not how to cook it, or you may want to know which ingredients that dish needs (turn on **Allow AI to suggest extra ingredients?** if you are willing to buy what is missing). You may also want a new way to cook food you already have, or ask for something else related to cooking. The settings guide the Chef, and the chat lets you steer it.
* **Contextual Memory:** The Chef remembers the ingredients and conversation history, allowing for follow-up tweaks (e.g., *"Make it spicier"* or *"Change chicken to tofu"*).
* **Summary Memory:** Conversation context is kept through LangChain's `ConversationSummaryMemory`.
* **Conversation History:** Previous messages are listed in a collapsible "Conversation History" panel above the chat box.
* **One-Click Export:** Download the latest recipe as a `.txt` file.

### 🛡️ Robust Error Handling
* **Quota Management:** Automatically detects `429 Quota Exceeded` errors from the API and suggests solutions (waiting a few minutes or trying again tomorrow).
* **API Key Security:** Keys are handled via session state and never stored permanently.
* **Invalid Key Detection:** An invalid API key triggers a clear message in the interface.
* **Graceful Fallback:** Any other technical error is shown as readable error details.

### 🧯 Handling Wrong or Non-Food Images
Chef AI does not run a separate check to verify that an uploaded photo really contains food. If a non-food image is sent, the app keeps running without raising an error. This is handled on the user's side through the following:
* **Editable Ingredient Container:** Below the detected list, an **"✏️ Need corrections? Click here to Edit"** panel lets the user fix typos, delete wrong items, add missing ones, or replace the whole list with their own.
* **Save Changes Button:** Edits only take effect after clicking **✅ Save Changes**, and the saved list is the one used in the recipe stage.
* **Clear & Restart Button:** One click in the sidebar wipes the ingredient list and resets both the upload and camera widgets, so a wrong photo can be discarded.
* **Empty Result Warning:** If the model returns nothing, the app shows a "No ingredients detected" warning. The same warning also appears after a failed detection, because the list is empty in both cases.

---

## 🎯 Context & Problem Statement

Chef AI is built around a simple everyday situation: you have some ingredients at home but no idea what to cook with them. Three things make that harder than it needs to be. Each one below describes a real friction point that the app is designed around, and the sections after it explain how the app answers each of them.

### 🥘 The Problems
1. **Listing ingredients by hand is tedious.** Many recipe finders and chatbots start from typed text. Before you get any suggestion, you have to look through the fridge or pantry and type every item. With many small items this is slow, and it is easy to forget something that could have been used.
2. **A fixed recipe does not adapt to your preferences.** A recipe found online is written for a general audience. It may use a cooking method or flavor you don't want, or call for extra ingredients you don't have. Changing it usually means searching again or editing the recipe yourself.
3. **Recipes are not always available in the language you are most comfortable with.** A cook who prefers Indonesian, for example, may have to translate an English recipe before following it.

### 💡 The Solution
Each of them maps onto a part of the application:
1. 📸 **Addressing manual ingredient entry.** Gemini Vision reads a photo of the fridge or pantry and produces the ingredient list automatically. Since the result may be incomplete or wrong (for example with an unclear photo or a non-food image), the detected list can be edited before it is used.
2. 🧠 **Addressing one-size-fits-all recipes.** A dynamic prompting system converts the user's flavor, method, dietary, and inventory choices into instructions for the agent, and the chat lets the user keep refining the recipe with follow-up requests.
3. 🌐 **Addressing the language gap.** A language selector in the sidebar sets the language for both the detected ingredient list and the generated recipe, so the user can choose English or Indonesian.

### 🧩 Problem, Solution, and Where It Lives in the Code

| Problem | How Chef AI addresses it | Where to find it |
| :--- | :--- | :--- |
| Typing every ingredient by hand | Gemini Vision reads the photo and returns a bulleted list that the user can correct | `koki.py`, Tab 1 (vision call and the edit panel) |
| Recipes that ignore personal preferences | Four settings become instruction text, which is combined into one system prompt, and the chat allows follow-up changes with memory | `prompt_function.py` and the agent section of `koki.py` |
| Recipes in an unfamiliar language | A sidebar language selector tells the model which language to answer in | Sidebar of `koki.py` and `prompt_for_recipe_type` |
| AI mistakes in detection (a problem that automation itself creates) | The list is editable, saved only on **Save Changes**, and can be cleared with **Clear Ingredients & Restart** | `koki.py`, Tab 1 and sidebar |

### 🧭 Why This App Was Built
The goal of Chef AI is to shorten the path from "this is what I have" to "this is what I can cook", while keeping the user in control of every step. The photo replaces typing, the settings replace a one-size-fits-all recipe, and the editable list and chat make sure the user can correct the AI instead of simply accepting its output.

The project also shows how several building blocks can work together in one small application: a vision model that reads images, dynamic prompt building, an agent that can reason and use a tool, conversation memory, and a Streamlit interface that keeps the whole flow in one place. Because the app asks the user for their own Gemini API key in the sidebar, it does not contain a built-in key.

The chat is part of that goal. Not everyone starts from "I have no idea what to cook". Some people already have a dish in mind but do not know how to cook it or which ingredients it needs. Others already have the food but want a new way to prepare it, or have a different need altogether. For these cases the user can simply say what they want in the chat instead of relying only on the preset settings.

Chef AI is a cooking helper, not a replacement for judgment in the kitchen. The limitations section below explains where its output needs to be double-checked.

---

## 🛠️ Tech Stack
* **LLM Provider:** Google Generative AI (Gemini 2.5 Flash).
* **Vision Model:** Gemini Vision (for image analysis).
* **Framework:** Streamlit (Frontend & State Management).
* **Orchestration:** LangChain (Agents, Memory, Tools).
* **Image Processing:** Pillow (PIL).
* **Search Tool:** DuckDuckGo Search API.

### 🧩 Component Roles
The table below lists each layer of the app, the tool used for it, and what that tool is responsible for.

| Layer | Tool | Role |
| :--- | :--- | :--- |
| **Frontend & state** | Streamlit (`st.session_state`, tabs, sidebar, chat UI) | Four-tab interface, API key input, language switch, reset buttons, and in-session memory |
| **Vision** | `google-genai` client with Gemini 2.5 Flash | Reads the uploaded or captured image and returns a bulleted ingredient list |
| **Image handling** | Pillow (PIL) | Opens the uploaded or camera image before it is sent to the vision model |
| **Agent reasoning** | LangChain `create_react_agent` + `AgentExecutor` | Reason-and-act loop that writes the recipe and decides when to call a tool |
| **Prompt template** | `hwchase17/react-chat` from LangChain Hub (pulled with the LangSmith client) | Base ReAct chat template, extended with the Chef persona and user settings |
| **LLM wrapper** | `langchain-google-genai` (`ChatGoogleGenerativeAI`, temperature 0.7) | Connects the agent to Gemini 2.5 Flash |
| **Memory** | `ConversationSummaryMemory` | Keeps a running summary of the conversation for follow-up edits |
| **Web search tool** | `DuckDuckGoSearchRun` | Lets the Chef look things up when it needs outside information |
| **Dynamic prompting** | `prompt_function.py` | Builds flavor, cooking method, dietary, and ingredient-rule instructions, then assembles the final system prompt |

---

## 🚀 How It Works
1.  **Authentication:** User inputs their Google API Key.
2.  **Detection:** User uploads a photo. The Vision model extracts ingredients.
3.  **Configuration:** User selects preferences (Spicy, Frying, Healthy Mode).
4.  **Prompt Engineering:** The system builds a dynamic system prompt based on the configuration.
5.  **Generation:** The LangChain Agent processes the request and outputs the structured recipe.

### 🔎 The Five Steps in Detail
1.  **Authentication.** The API key is typed into a password field in the sidebar and stored only in Streamlit session state. It is used to create the Gemini client for image analysis and the LangChain wrapper for the agent. Until a key is entered, the app shows a warning asking for it.
2.  **Detection.** The uploaded or captured image is opened with Pillow and sent to Gemini 2.5 Flash together with a short instruction. That instruction asks for a bulleted list of the visible food ingredients only, written in the selected output language. The reply is saved as the ingredient list and displayed, and the user can edit it.
3.  **Configuration.** In the Generate Recipe tab the user picks a taste profile (one or more), a cooking method, whether extra ingredients are allowed, and whether healthy options should be prioritized.
4.  **Prompt Engineering.** Each setting is turned into a block of instruction text by its own function in `prompt_function.py`. The final builder, `prompt_for_recipe_type`, combines those blocks with the ingredient list, the language rules, and the output format rules. The result is placed in front of the `hwchase17/react-chat` template, so the agent starts every conversation with the Chef persona and the user's constraints already in place.
5.  **Generation.** The user types a request in the chat box. The ReAct agent reasons about it, may call the DuckDuckGo search tool, and returns the final answer. The answer is shown in the chat, added to the Conversation History, and kept as the latest recipe for the download button.

### 🔄 Application Flowchart

```mermaid
flowchart TD
    A["User enters Google API Key and picks output language (sidebar)"] --> B["Upload image or take a photo"]
    B --> C["Gemini 2.5 Flash Vision scans the image"]
    C --> D["Bulleted ingredient list"]
    D --> E{"List correct?"}
    E -- "No (wrong or missing items)" --> F["Edit in the correction container, then Save Changes"]
    F --> D
    E -- "Yes" --> G["Choose flavor, cooking method, extra ingredients, healthy mode"]
    G --> H["prompt_function.py builds the dynamic system prompt"]
    H --> I["LangChain ReAct Agent (Gemini 2.5 Flash + DuckDuckGo tool)"]
    I --> J["Structured recipe: Name, Ingredients, Instructions"]
    J --> K["Follow-up chat with summary memory"]
    K --> I
    J --> L["Download as .txt"]
```

### 🧭 Interface Walkthrough
The app has a sidebar and four tabs. This is what each part does.

**Sidebar (Navigation)**
* **API key box:** A password field for the Google Gemini API key.
* **🗑️ Clear Ingredients & Restart:** A full reset. It clears the ingredient list, the chat, and both the upload and camera widgets.
* **🔄 Start New Recipe Chat:** A lighter reset. It clears the chat and the latest recipe but keeps the ingredient list.
* **🌐 Select Output Language / Pilih Bahasa:** Chooses English or Indonesian for the detected ingredient list and for the recipes.

**Tab 1, Detect Ingredients.** The user uploads an image or turns on the camera with a checkbox and takes a picture. After an image is chosen, a preview appears with a **🔍 Detect Ingredients** button. While the model works, a "Scanning your fridge..." spinner is shown. The detected list appears with a success message and an edit panel for corrections.

**Tab 2, Generate Recipe.** The tab shows the current ingredient list, the four preference controls, the Conversation History panel, and the chat box. The chat box only appears once an ingredient list exists. When the Chef finishes, a **Download Recipe as Txt** button appears.

**Tab 3, How to Use.** A built-in five-step guide that covers the API key, scanning, configuring the meal, chatting with the Chef, and reviewing past recipes.

**Tab 4, FAQ & Info.** Eleven short questions and answers, including what an API key is, why Gemini is used, whether the key is safe, what a quota error means, why the AI may miss ingredients, why recipes may include unscanned pantry items, how to request diets such as Halal or Keto, and how the Conversation History works.

### 🔁 Session Behavior Worth Knowing
* Changing the flavors, cooking method, extra-ingredient toggle, or healthy mode **rebuilds the agent and clears the chat**, so every recipe is consistent with the active settings.
* Changing the **output language** also clears the detected ingredient list and the last recipe, so you need to run **🔍 Detect Ingredients** again after switching languages. Uploading or capturing a new image resets them the same way.
* **🔄 Start New Recipe Chat** clears the conversation but keeps the current ingredient list.
* **🗑️ Clear Ingredients & Restart** removes the ingredient list, the chat, and resets both the upload and camera widgets.
* Everything lives in Streamlit session state, so refreshing the page wipes the session. Session state is the temporary memory Streamlit keeps for one open browser tab.

---

## 📦 Installation & Usage

### 📋 Prerequisites
* **Python** 3.9+
* **Package Manager** pip
* A **Google Gemini API Key** (subject to the quota limits of your Google account or plan)
* An internet connection, since the app calls the Gemini API, pulls the ReAct prompt template from LangChain Hub, and uses DuckDuckGo search

### 🛠️ Setup

1.  **Clone the Repository**
    ```bash
    git clone https://github.com/viochris/ai-recipe-generator.git
    cd ai-recipe-generator
    ```

2.  **Install Dependencies**
    ```bash
    pip install -r requirements.txt
    ```

3.  **Run the Application**
    ```bash
    streamlit run koki.py
    ```

4.  **Getting Started**
    * Get your API Key from [Google AI Studio](https://aistudio.google.com/).
    * Enter the key in the Sidebar.
    * Go to **Tab 1** to scan your food, then **Tab 2** to cook!

> ℹ️ **Note:** `requirements.txt` does not pin Streamlit, and the app uses newer Streamlit options (`show_time` on `st.spinner` and `on_click="ignore"` on `st.download_button`). If you hit an error about those arguments, upgrade with `pip install --upgrade streamlit`.

> 💡 **Tip:** A virtual environment is recommended to avoid dependency conflicts (`python -m venv venv`, then activate it before running `pip install`).

### 🗂️ Project Structure

```text
ai-recipe-generator/
├── koki.py               # Main Streamlit app: UI, vision detection, agent, chat, state
├── prompt_function.py    # Dynamic prompt builders (flavor, method, diet, extras, final prompt)
├── requirements.txt      # Python dependencies
├── assets/               # Screenshots and sample input images
│   ├── detection_preview.png
│   ├── recipe_preview.png
│   ├── instruction_layout_before.png
│   ├── instruction_layout_after.png
│   ├── ingredients_example_1.webp
│   └── ingredients_example_2.jpg
├── LICENSE
└── README.md
```

---

## 📷 Gallery & Demos

This gallery has two parts. The first part shows the application interface in four screenshots, and the second part shows two sample photos you can use to try the app. Each image has a short explanation of what it shows, what it is for, and what is happening in it.

### 🖥️ Application Interface

**1. Phase 1: Ingredient Detection (the starting screen)**
This screenshot shows the Detect Ingredients tab in its initial state, before an API key is entered and before any image is uploaded. It is the screen where Phase 1 begins. Here is what is visible:
* **Sidebar:** the password field for the API key, the **Clear Ingredients & Restart** and **Start New Recipe Chat** buttons, and the output language selector with **English** selected.
* **Upload box:** "Upload Your Image Here" with an **Upload** button, which accepts JPG, JPEG, PNG, and WEBP files up to 200MB per file. The box itself lists the formats as JPG, PNG, and WEBP.
* **Camera option:** "Or snap a photo directly", with an **Enable Camera / Buka Kamera** checkbox. The "Take a picture" area is greyed out because the camera stays disabled until the checkbox is ticked.

What happens next is not shown in this screenshot. Once an image is uploaded or captured, a preview and a **🔍 Detect Ingredients** button appear. After the button is clicked, the AI scans the image, shows the ingredient list, and lets you edit that list if needed.
![Detection UI](assets/detection_preview.png)

**2. Phase 2: Recipe Settings (the Generate Recipe tab)**
This screenshot shows the Generate Recipe tab before any ingredients have been detected. Under "Your Ingredients List:" the app shows a yellow warning telling the user to upload an image first at Detect Ingredients. This is the guard that prevents chatting with the Chef before an ingredient list exists. Below the warning are the four preference controls with their default values:
* **Taste profile:** a multi-select box with **Spicy** selected by default.
* **Cooking method:** a drop-down with **Surprise Me (Any Method)** selected.
* **Allow AI to suggest extra ingredients?** An unchecked checkbox, which means strict mode by default.
* **Prioritize healthy options?** An unchecked checkbox.

These controls are what the Adaptive Recipe Engine turns into instructions for the agent. The tab continues below the area shown here with the Conversation History panel and, once ingredients exist, the chat box. The actual recipe results appear in the next two screenshots.
![Recipe Settings UI](assets/recipe_preview.png)

**3. The Chef's Recipe: First Result (Before Refining)**
This screenshot shows the Chef's first answer for a dish called *Crispy Air-Fried Spicy Umami Tofu*. The user only asked the Chef to make a tasty recipe, with no request about the layout. The answer follows the structure the prompt asks for: a recipe name, an **Ingredients** list with nine items, and an **Instructions** part with four steps. The ingredients are displayed as a clean bulleted list, but the Instructions are displayed as **one paragraph**, with "Step 1", "Step 2", "Step 3", and "Step 4" running together. All the content is there, but the steps are harder to read while cooking.

The chili peppers, shallots, and chili paste in this recipe also appear in the second sample photo below. Items such as tofu, cornstarch, and soy sauce do not appear in that photo. The screenshot does not show how they were added. The ingredient list can be edited by the user, and the Chef can add items when extra ingredients are allowed.
![Instructions Before](assets/instruction_layout_before.png)

**4. The Chef's Recipe: After Asking for More Detail and a List**
This screenshot shows the answer after the user asked in the chat for the Instructions to be written as a list and to be more detailed. The Instructions are now a numbered list of five steps. Each step starts with a short bold title (Prepare the Tofu Base, Air-Fry for Maximum Crispiness, Infuse the Spicy Aromatics, Build the Umami Sauce, and Combine and Serve) and is followed by a fuller explanation, including temperatures and timings.

The Chef rewrote the whole answer, not only the layout, so the ingredient list also changed slightly. For example, cornstarch is 2 tbsp in the first result and 1 tbsp in the second, mushroom seasoning powder no longer appears, and an optional garlic paste is added.
![Instructions After](assets/instruction_layout_after.png)

#### 🔍 Why the Two Results Look Different
1. **What was asked in each case.** For the first result, the user only asked the Chef to make a tasty recipe. There was no request about the layout or the level of detail. For the second result, the user asked in the chat for the Instructions to be written as a list and to be more detailed.
2. **What the system prompt controls.** The system prompt built by `prompt_for_recipe_type` gives the Chef a content structure: a recipe name, an ingredients list, and short instruction lines that begin with `Step 1:`, `Step 2:`, and so on. It asks for a "simple, direct recipe". It does not say how the steps must look on screen, for example as a numbered list or with a blank line between the steps. In other words, the prompt sets what the recipe contains, but it does not strongly enforce how the recipe is displayed.
3. **Why the first result shows one paragraph.** The app displays the Chef's answer with Streamlit's markdown renderer. In markdown, lines written one after another without a blank line between them are joined into a single paragraph on screen. The Ingredients appear as a proper list because each line starts with a `-` bullet, which markdown understands as a list. The `Step 1:`, `Step 2:` lines have no list syntax and no blank lines between them, so a likely reason is that they were merged into one block, as the first screenshot shows.
4. **Why the second result is a list.** The user asked for it directly in the chat. The Chef remembers the conversation through `ConversationSummaryMemory`, so a follow-up message is treated as an instruction about the same recipe. When the Chef was asked for a list and more detail, it rewrote its answer with numbered items, short bold titles, and fuller explanations. Each item sits on its own line with spacing, which is why the second screenshot is easier to follow while cooking.

#### ⚠️ Good to Know About the Layout
* **The layout is not guaranteed to be neat.** The recipe is written by a language model, so the wording and formatting can differ from one run to another, even with the same settings. A tidy list in one run does not promise a tidy list in every run, and a single paragraph in one run does not mean something is broken.
* **Option 1: Adjust the system prompt.** If you want a tidy layout by default, edit the OUTPUT STRUCTURE part at the end of `prompt_for_recipe_type` in `prompt_function.py` and describe the layout you want. For example, you could ask for numbered steps with a blank line between them, such as `1. **[Short step title]:** [Instruction]`. This applies to every recipe, so you do not need to ask again in the chat. Test the change after editing, because the model may still vary its formatting.
* **Option 2: Describe the layout in the chat.** If you prefer not to touch the system prompt, simply tell the Chef the layout you want when you chat with it. For example: *"Please rewrite the instructions as a numbered list, one step per line, with a short bold title and a more detailed explanation for each step."* This only affects the current conversation, so you may need to repeat it for a new recipe. Remember that changing the settings (flavors, cooking method, extra ingredients, or healthy mode) clears the chat.
* **More detail means a longer answer.** A detailed list uses more tokens than a compact recipe, so it can take slightly longer and use more of your API quota. This is the trade-off against the **Efficiency First** design.

---

### 🥗 Sample Inputs (Try these!)
Don't have ingredients ready? You can use these sample images provided in the `assets/` folder to test the capabilities of the Vision Model:

<p float="left">
  <img src="assets/ingredients_example_1.webp" width="45%" title="Mixed Vegetables">
  &nbsp; &nbsp; <img src="assets/ingredients_example_2.jpg" width="45%" title="Chilies, Shallots, and Pastes">
</p>

* **Left (`ingredients_example_1.webp`):** fresh produce in a green leaf-shaped bowl, made up of leafy greens, tomatoes, corn cobs, carrots, and limes. It is a good test of how the Vision Model handles several different whole vegetables and fruits in one photo.
* **Right (`ingredients_example_2.jpg`):** red chili peppers, shallots, and two small glass bowls holding a red paste and a pale pink paste, placed on a striped kitchen towel. It tests whether the model can recognize prepared ingredients such as pastes in addition to whole produce.

---

## ⚠️ System Limitations

### 🏗️ Architectural Limitations
* **No built-in food validation.** The app does not check whether an uploaded image actually contains food. A non-food photo will not trigger an error, and the app keeps running. This is mitigated by the editable ingredient container described above, which lets the user correct or clear the list before cooking, but the check is manual rather than automatic.
* **Session-only memory.** All state lives in Streamlit session state. Refreshing the page erases the ingredient list, chat, and recipe, so favorite recipes should be downloaded or copied before closing the tab.
* **Bring your own API key.** The app depends on the user's own Gemini key and its quota. When the quota is exhausted, the user has to wait before generating anything else. Note that one chat message can consume several API calls, because the ReAct agent may reason in multiple steps and the summary memory also calls the model.
* **External dependencies at runtime.** The ReAct prompt template is pulled from LangChain Hub on each agent build, and the search tool relies on DuckDuckGo, so the app needs a working internet connection beyond the Gemini API itself.

### 🔬 Model & Domain Limitations
* **Vision accuracy depends on the photo.** Dark, blurry, or cluttered images can cause missed or misidentified ingredients.
* **Generated recipes are not guaranteed to be correct.** LLM output can contain odd combinations or inaccurate cooking times. Always make sure meat is thoroughly cooked and trust your own judgment over the AI when a step looks wrong.
* **Pantry staples are assumed.** Even in strict mode, basic seasoning (salt, pepper, water) is allowed, so a recipe may include items that were not scanned.
* **Dietary needs beyond the Healthy toggle are prompt-based.** Requirements such as Halal, Keto, or Vegan are handled by typing them into the chat, not by a dedicated filter, so they should be double-checked.
* **The layout of the Instructions is not fixed.** By default the steps are short lines that markdown can merge into one paragraph, as shown in the gallery above. The layout can be improved through the system prompt or by asking in the chat, but the result still depends on the model.

---

## 🚀 Future Work
* **Add an image validation step.** Run a lightweight check (for example, asking the vision model whether the image contains food before extracting ingredients) so non-food uploads are flagged automatically instead of relying only on manual correction.
* **Dedicated dietary filters.** Add built-in options for Halal, Vegetarian, Vegan, Keto, and allergen exclusion, rather than depending on chat instructions alone.
* **Persistent favorites.** Let users save recipes beyond a single session, for example through local storage or a small database.
* **Model selection in the UI.** Allow switching between Gemini models directly from the sidebar, which would also give users an option when one model hits its quota.
* **Nutrition estimates.** Show approximate calories and macros per serving alongside each recipe.
* **Portion and serving control.** Let users specify how many servings they need and scale quantities accordingly.
* **One-click recipe button.** Add a **Make a Recipe** button to the Generate Recipe tab that sends a default request using the current ingredients and settings, so users who just want a quick suggestion do not have to type anything. The chat would stay available as the alternative for users who have a specific dish or request in mind.
* **Numbered instructions by default.** For anyone who wants the first answer to already show its steps as a clearly separated numbered list, the output structure at the end of `prompt_for_recipe_type` in `prompt_function.py` can be adjusted to ask for numbered steps with a blank line between them, so the layout no longer depends on a follow-up request in the chat. This would trade a little of the **Efficiency First** brevity for readability.

---

## 📄 License
This project is licensed under the **MIT License**. See the [LICENSE](LICENSE) file for details.

---
**Author:** [Silvio Christian, Joe](https://www.linkedin.com/in/silvio-christian-joe)
*"Turning leftovers into gourmet meals, one prompt at a time."*
