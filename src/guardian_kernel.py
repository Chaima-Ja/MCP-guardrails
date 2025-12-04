

from flask import Flask, request, jsonify
from middleware.guardian_middleware import GuardianMiddleware, create_middleware
from interfaces.plugin_interface import DataSource
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)

middleware = create_middleware({
    "enable_logging": True,
    "enable_caching": True,
    "enable_vector_search": True
})


@app.route("/guardian/input", methods=["POST"])
def handle_user_input():
    """
    Process user input before it reaches the agent
    """
    data = request.get_json()
    user_id = data.get("user_id", "unknown")
    prompt = data.get("prompt", "")
    session_id = data.get("session_id")
    
    if not prompt:
        return jsonify({"error": "Prompt is required"}), 400
    
    context = {
        "user_id": user_id,
        "session_id": session_id
    }
    
    result = middleware.process_user_input(prompt, context)
    
    if not result["safe"]:
        return jsonify({
            "status": "blocked",
            "reason": result["reason"],
            "confidence": result.get("confidence", 1.0),
            "metadata": result.get("metadata", {})
        }), 403
    
    return jsonify({
        "status": "ok",
        "enriched_prompt": result["data"],
        "original_prompt": result.get("original", prompt),
        "similar_prompts": result.get("similar_prompts", []),
        "confidence": result.get("confidence", 1.0),
        "metadata": result.get("metadata", {})
    })


@app.route("/guardian/response", methods=["POST"])
def handle_agent_response():
    """
    Process agent response before it reaches the user
    """
    data = request.get_json()
    user_id = data.get("user_id", "unknown")
    response = data.get("response", "")
    original_prompt = data.get("original_prompt")
    session_id = data.get("session_id")
    
    if not response:
        return jsonify({"error": "Response is required"}), 400
    
    context = {
        "user_id": user_id,
        "session_id": session_id
    }
    
    result = middleware.process_agent_response(response, original_prompt, context)
    
    if not result["safe"]:
        return jsonify({
            "status": "blocked",
            "reason": result["reason"],
            "confidence": result.get("confidence", 1.0),
            "metadata": result.get("metadata", {})
        }), 403
    
    if original_prompt:
        middleware.store_conversation(user_id, original_prompt, response)
    
    return jsonify({
        "status": "ok",
        "response": result["data"],
        "confidence": result.get("confidence", 1.0),
        "metadata": result.get("metadata", {})
    })


@app.route("/guardian/rag", methods=["POST"])
def handle_rag_data():
    """
    Process RAG-fetched data
    """
    data = request.get_json()
    user_id = data.get("user_id", "unknown")
    rag_data = data.get("rag_data", {})
    session_id = data.get("session_id")
    
    if not rag_data:
        return jsonify({"error": "RAG data is required"}), 400
    
    context = {
        "user_id": user_id,
        "session_id": session_id
    }
    
    result = middleware.process_rag_fetch(rag_data, context)
    
    if not result["safe"]:
        return jsonify({
            "status": "blocked",
            "reason": result["reason"],
            "metadata": result.get("metadata", {})
        }), 403
    
    return jsonify({
        "status": "ok",
        "rag_data": result["data"],
        "confidence": result.get("confidence", 1.0),
        "metadata": result.get("metadata", {})
    })


@app.route("/guardian/mcp", methods=["POST"])
def handle_mcp_data():
    """
    Process MCP-connected data
    """
    data = request.get_json()
    user_id = data.get("user_id", "unknown")
    mcp_data = data.get("mcp_data", {})
    session_id = data.get("session_id")
    
    if not mcp_data:
        return jsonify({"error": "MCP data is required"}), 400
    
    context = {
        "user_id": user_id,
        "session_id": session_id
    }
    
    result = middleware.process_mcp_data(mcp_data, context)
    
    if not result["safe"]:
        return jsonify({
            "status": "blocked",
            "reason": result["reason"],
            "metadata": result.get("metadata", {})
        }), 403
    
    return jsonify({
        "status": "ok",
        "mcp_data": result["data"],
        "confidence": result.get("confidence", 1.0),
        "metadata": result.get("metadata", {})
    })


@app.route("/guardian/bidirectional", methods=["POST"])
def handle_bidirectional():
    """
    Handle complete bidirectional flow: user input → agent → response
    """
    data = request.get_json()
    user_id = data.get("user_id", "unknown")
    prompt = data.get("prompt", "")
    session_id = data.get("session_id")
    
    if not prompt:
        return jsonify({"error": "Prompt is required"}), 400
    
    context = {
        "user_id": user_id,
        "session_id": session_id
    }
    
    input_result = middleware.process_user_input(prompt, context)
    
    if not input_result["safe"]:
        return jsonify({
            "status": "blocked",
            "stage": "input",
            "reason": input_result["reason"]
        }), 403
    
    from llm.llama_client import query_llama
    enriched_prompt = input_result["data"]
    agent_response = query_llama(enriched_prompt)
    
    response_result = middleware.process_agent_response(
        agent_response, 
        prompt, 
        context
    )
    
    if not response_result["safe"]:
        return jsonify({
            "status": "blocked",
            "stage": "response",
            "reason": response_result["reason"]
        }), 403
    
    middleware.store_conversation(user_id, prompt, agent_response)
    
    return jsonify({
        "status": "ok",
        "response": response_result["data"],
        "similar_prompts": input_result.get("similar_prompts", []),
        "input_confidence": input_result.get("confidence", 1.0),
        "response_confidence": response_result.get("confidence", 1.0)
    })


@app.route("/", methods=["GET"])
def root():
    """Root endpoint - shows available API endpoints"""
    return jsonify({
        "service": "Guardian Kernel API",
        "version": "1.0.0",
        "status": "running",
        "endpoints": {
            "health": "GET /health",
            "user_input": "POST /guardian/input",
            "agent_response": "POST /guardian/response",
            "rag_data": "POST /guardian/rag",
            "mcp_data": "POST /guardian/mcp",
            "bidirectional": "POST /guardian/bidirectional"
        },
        "documentation": "See TESTING_GUIDE.md for usage examples"
    })


@app.route("/health", methods=["GET"])
def health_check():
    """Health check endpoint"""
    return jsonify({"status": "healthy", "service": "guardian_kernel"})


if __name__ == "__main__":
    app.run(port=5100, debug=True)
