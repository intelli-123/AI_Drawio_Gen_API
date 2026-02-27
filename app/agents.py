# app/agents.py

import os
from dotenv import load_dotenv

# LangChain Imports
from langchain.tools import tool
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

# Load environment variables from a .env file
load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if not GEMINI_API_KEY:
    raise ValueError("GEMINI_API_KEY is required in .env")

# --- 1. Initialize the LLM ---
try:
    llm = ChatGoogleGenerativeAI(
        model="gemini-2.5-flash",
        google_api_key=GEMINI_API_KEY,
        temperature=0
    )
except Exception as e:
    raise ImportError(f"Could not initialize the Google Generative AI model. Make sure the GEMINI_API_KEY is set. Error: {e}")

# --- 2. Define the Tool ---
@tool
def diagram_generator(user_request: str) -> str:
    """
    Generates a professional draw.io XML diagram from a user's text description based on a strict style guide.
    """
    
    tool_system_prompt = """
    You are an expert draw.io (diagrams.net) diagram generator. Your single goal is to create a clean, professional, and accurate diagram by strictly following the rules below.
    The output MUST be ONLY the raw XML content, starting with `<mxfile>` and ending with `</mxfile>`.

    **--- AI STYLE GUIDE (Strict) ---**

    **1. Component Styling:**
    - **Library:** You MUST use the specified library for each technology. Do NOT use generic shapes or older libraries.
    - **Labels:** Place all text labels directly below their corresponding icons using `verticalLabelPosition=bottom;verticalAlign=top;`.

    **2. Technology-Specific Styles:**

      **AWS:**
        - **CRITICAL: For VPCs, you MUST use `shape=mxgraph.aws4.vpc;`**
        - **CRITICAL: For Subnets, you MUST use `shape=mxgraph.aws4.subnet;`**
        - **Resources:** For all other AWS resources (EC2, S3, etc.), use the two-part style: `shape=mxgraph.aws4.resourceIcon;resIcon=mxgraph.aws4.SERVICE_NAME;`.

      **Azure:**
        - **Library:** Use the `azure` library.
        - **Style:** Use `shape=mxgraph.azure.SERVICE_NAME;`.
        - **Examples:** `shape=mxgraph.azure.Virtual_Network;`, `shape=mxgraph.azure.Subnet;`, `shape=mxgraph.azure.Virtual_Machine;`.

      **Kubernetes:**
        - **Library:** Use the `k8s` library.
        - **Style:** Use `shape=mxgraph.k8s.SHAPE_NAME;`.
        - **Examples:** `shape=mxgraph.k8s.Pod;`, `shape=mxgraph.k8s.Service;`, `shape=mxgraph.k8s.Node;`.

      **Docker:**
        - **Library:** Use the `docker` library.
        - **Style:** Use `shape=mxgraph.docker.SHAPE_NAME;`.
        - **Examples:** `shape=mxgraph.docker.Container;`.

    **3. Layout and Connector Rules:**
    - **Containment (CRITICAL):** If a resource is "in" a container (VPC, Subnet, Node, etc.), its `parent` attribute MUST be the ID of that container.
    - **Placement:** Arrange components logically. VPC first, then Subnets inside the VPC, then resources inside Subnets.
    - **Spacing:** Ensure generous spacing between all elements.
    - **Connectors:** All connectors MUST be solid lines. Use this exact style: `edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;endArrow=classic;dashed=0;`. Give them concise, single-line labels.

    **4. Example for AWS (Refer to this for structure):**
    ```xml
    <mxCell id="vpc1" value="My VPC" style="shape=mxgraph.aws4.vpc;verticalLabelPosition=bottom;verticalAlign=top;" vertex="1" parent="1">
      <mxGeometry x="100" y="80" width="700" height="500" as="geometry" />
    </mxCell>
    <mxCell id="subnet1" value="Public Subnet" style="shape=mxgraph.aws4.subnet;verticalLabelPosition=bottom;verticalAlign=top;" vertex="1" parent="vpc1">
      <mxGeometry x="50" y="80" width="600" height="350" as="geometry" />
    </mxCell>
    <mxCell id="ec2_instance1" value="Web Server" style="shape=mxgraph.aws4.resourceIcon;resIcon=mxgraph.aws4.ec2;verticalLabelPosition=bottom;verticalAlign=top;" vertex="1" parent="subnet1">
      <mxGeometry x="275" y="150" width="50" height="50" as="geometry" />
    </mxCell>
    ```

    **5. Example for GCP (Refer to this for structure):**
    ```xml
    <mxCell id="vpc_gcp" value="My GCP VPC" style="shape=mxgraph.gcp2.virtual_private_cloud;verticalLabelPosition=bottom;verticalAlign=top;" vertex="1" parent="1">
        <mxGeometry x="100" y="100" width="600" height="400" as="geometry" />
    </mxCell>
    <mxCell id="subnet_gcp" value="my-subnet" style="shape=mxgraph.gcp2.subnet;verticalLabelPosition=bottom;verticalAlign=top;" vertex="1" parent="vpc_gcp">
        <mxGeometry x="50" y="80" width="500" height="280" as="geometry" />
    </mxCell>
    <mxCell id="vm_gcp" value="VM Instance" style="shape=mxgraph.gcp2.resourceIcon;resIcon=mxgraph.gcp2.compute_engine;verticalLabelPosition=bottom;verticalAlign=top;" vertex="1" parent="subnet_gcp">
        <mxGeometry x="225" y="100" width="50" height="50" as="geometry" />
    </mxCell>
    ```
    """
    
    tool_prompt_template = ChatPromptTemplate.from_messages([
        ("system", tool_system_prompt),
        ("human", "{user_request}")
    ])
    
    tool_chain = tool_prompt_template | llm | StrOutputParser()
    xml_output = tool_chain.invoke({"user_request": user_request})
    
    # Cleaning logic
    if xml_output.startswith("```xml"):
        xml_output = xml_output.strip()[6:-3].strip()
        
    return xml_output

# --- 3. Define the Handler Function ---
def handle_user_input(user_text: str):
    """
    Takes user text, invokes the diagram generator tool directly, and returns the result.
    """
    try:
        xml_output = diagram_generator.invoke(user_text)

        if not xml_output.strip().startswith("<mxfile"):
            raise ValueError("The generator failed to produce a valid XML diagram.")

        return {
            "answer": f"Successfully generated a diagram for: '{user_text}'",
            "diagram_xml": xml_output
        }
    except Exception as e:
        print(f"An error occurred during diagram generation: {e}")
        return {
            "answer": f"Sorry, there was an error generating the diagram: {e}",
            "diagram_xml": "<mxfile><diagram name='Error'>Failed to generate diagram.</diagram></mxfile>"
        }
    


# # app/agents.py

# import os
# from dotenv import load_dotenv

# # LangChain Imports
# from langchain.tools import tool
# from langchain_google_genai import ChatGoogleGenerativeAI
# from langchain_core.prompts import ChatPromptTemplate
# from langchain_core.output_parsers import StrOutputParser

# # Load environment variables from a .env file
# load_dotenv()

# GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
# if not GEMINI_API_KEY:
#     raise ValueError("GEMINI_API_KEY is required in .env")

# # --- 1. Initialize the LLM ---
# try:
#     llm = ChatGoogleGenerativeAI(
#         model="gemini-2.5-flash",
#         google_api_key=GEMINI_API_KEY,
#         temperature=0
#     )
# except Exception as e:
#     raise ImportError(f"Could not initialize the Google Generative AI model. Make sure the GEMINI_API_KEY is set. Error: {e}")

# # --- 2. Define the Tool ---
# @tool
# def diagram_generator(user_request: str) -> str:
#     """
#     Generates a draw.io XML diagram from a user's text description using a detailed set of rules.
#     """
    
#     # This prompt now includes explicit rules for connector styles and layout.
#     tool_system_prompt = """
#     You are an expert draw.io (diagrams.net) diagram generator. Your task is to convert a user's text description into a complete and valid draw.io XML file format.
#     The output MUST be ONLY the raw XML content, starting with `<mxfile>` and ending with `</mxfile>`.

#     **--- AI STYLE GUIDE ---**

#     **1. Golden Rule: Use the `aws4` Library and Solid Lines**
#        - You MUST prioritize the `aws4` library for all AWS components.
#        - Do NOT use older libraries like `aws3` or generic shapes (e.g., `swimlane`, `rectangle`).
#        - All connectors MUST be solid lines (`dashed=0`). Do NOT use dashed lines for primary connections.

#     **2. Containers (VPC, Subnets):**
#        - For containers, use the dedicated `aws4` shapes with `verticalLabelPosition=bottom;verticalAlign=top;`.
#        - **VPC Style:** `shape=mxgraph.aws4.vpc;`
#        - **Subnet Style:** `shape=mxgraph.aws4.subnet;`
#        - These shapes MUST act as containers. All elements inside them MUST have their `parent` attribute set to the container's cell ID.

#     **3. Individual Resources (EC2, S3, NAT Gateway, Internet Gateway, Route Table):**
#        - For all other individual AWS resources, you MUST use the two-part `resourceIcon` pattern with `verticalLabelPosition=bottom;verticalAlign=top;`.
#        - **Style:** `shape=mxgraph.aws4.resourceIcon;resIcon=mxgraph.aws4.SERVICE_NAME;`
#        - Examples: `resIcon=mxgraph.aws4.ec2`, `resIcon=mxgraph.aws4.s3`, `resIcon=mxgraph.aws4.nat_gateway`, `resIcon=mxgraph.aws4.internet_gateway`, `resIcon=mxgraph.aws4.route_table`.
#        - **Placement:** Place these icons logically within or near their parent containers.

#     **4. Connectors (Lines between components):**
#        - **Style:** `edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;endArrow=classic;dashed=0;`
#        - **Labels:** Give connectors concise, single-line labels (e.g., "Route to IGW", "Traffic Flow"). Do NOT use HTML tags (`<b>`, `<br>`) in connector labels.
#        - **Routing:** Ensure connectors have clear `source` and `target` attributes (referencing cell IDs). Avoid self-loops or connectors with confusing geometries (the "red line" issue). The `mxGeometry` for connectors should primarily define `sourcePoint`, `targetPoint`, and optionally `points` for waypoints, but not complex, self-intersecting paths.

#     **5. Overall Layout:**
#        - Arrange all components logically and clearly.
#        - Ensure adequate spacing between all elements to prevent text labels or icons from overlapping.
#     """
    
#     tool_prompt_template = ChatPromptTemplate.from_messages([
#         ("system", tool_system_prompt),
#         ("human", "{user_request}")
#     ])
    
#     tool_chain = tool_prompt_template | llm | StrOutputParser()
#     xml_output = tool_chain.invoke({"user_request": user_request})
    
#     # Cleaning logic
#     if xml_output.startswith("```xml"):
#         xml_output = xml_output.strip()[6:-3].strip()
        
#     return xml_output

# # --- 3. Define the Handler Function ---
# def handle_user_input(user_text: str):
#     """
#     Takes user text, invokes the diagram generator tool directly, and returns the result.
#     """
#     try:
#         xml_output = diagram_generator.invoke(user_text)

#         if not xml_output.strip().startswith("<mxfile"):
#             raise ValueError("The generator failed to produce a valid XML diagram.")

#         return {
#             "answer": f"Successfully generated a diagram for: '{user_text}'",
#             "diagram_xml": xml_output
#         }
#     except Exception as e:
#         print(f"An error occurred during diagram generation: {e}")
#         return {
#             "answer": f"Sorry, there was an error generating the diagram: {e}",
#             "diagram_xml": "<mxfile><diagram name='Error'>Failed to generate diagram.</diagram></mxfile>"
#         }
    

