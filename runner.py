def extract_proposal(response):
    for block in response.content:
        if block.type == "tool_use":
            return block.input
