def load_key(confirmation=True, file_name: str = '../Key.json'):
    import os
    import json
    import dashscope
    import getpass

    # Helper to detect Jupyter environment
    def in_notebook():
        try:
            from IPython import get_ipython
            if 'IPKernelApp' in get_ipython().config:  # Jupyter notebook
                return True
            if 'VSCODE_PID' in os.environ:  # VS Code notebook
                return True
        except:
            pass
        return False

    if os.path.exists(file_name):
        # Support JSON with comments by stripping common patterns
        with open(file_name, 'r', encoding='utf-8') as file:
            raw = file.read()
        try:
            import re
            # Remove /* ... */ block comments
            raw = re.sub(r"/\*.*?\*/", "", raw, flags=re.DOTALL)
            # Remove // ... line comments
            raw = re.sub(r"(^|\s)//.*$", "", raw, flags=re.MULTILINE)
            Key = json.loads(raw)
        except Exception as _:
            # Fallback to strict JSON parse
            with open(file_name, 'r', encoding='utf-8') as file2:
                Key = json.load(file2)

        # Backward-compatible: DashScope key management
        if "DASHSCOPE_API_KEY" in Key and Key["DASHSCOPE_API_KEY"].strip():
            existing_key = Key["DASHSCOPE_API_KEY"].strip()
            os.environ['DASHSCOPE_API_KEY'] = existing_key
            print(f"Detected DashScope key: {existing_key[:4]}...{existing_key[-4:]}")

            # Use the confirmation argument to skip the prompt for DashScope
            if confirmation:
                use_existing = input("Continue using this DashScope API key? (y/n): ").strip().lower()
            else:
                print("Auto-confirmation enabled. Using existing DashScope API key.")
                use_existing = 'y'

            if use_existing != 'y':
                new_key = getpass.getpass("Input new DashScope API key: ").strip()
                Key["DASHSCOPE_API_KEY"] = new_key
                with open(file_name, 'w', encoding='utf-8') as json_file:
                    json.dump(Key, json_file, indent=4, ensure_ascii=False)
                os.environ['DASHSCOPE_API_KEY'] = new_key

        # OpenAI-compatible generic variables (no prompt; just set if present)
        mapping = {
            'OAI_COMPAT_CHAT_BASE_URL': 'OAI_COMPAT_CHAT_BASE_URL',
            'OAI_COMPAT_CHAT_API_KEY': 'OAI_COMPAT_CHAT_API_KEY',
            'OAI_COMPAT_CHAT_MODEL': 'OAI_COMPAT_CHAT_MODEL',
            'OAI_COMPAT_EMBED_BASE_URL': 'OAI_COMPAT_EMBED_BASE_URL',
            'OAI_COMPAT_EMBED_API_KEY': 'OAI_COMPAT_EMBED_API_KEY',
            'OAI_COMPAT_EMBED_MODEL': 'OAI_COMPAT_EMBED_MODEL',
            'OAI_COMPAT_STREAMING': 'OAI_COMPAT_STREAMING',
            'OAI_COMPAT_TIMEOUT': 'OAI_COMPAT_TIMEOUT',
            'OAI_COMPAT_MAX_RETRIES': 'OAI_COMPAT_MAX_RETRIES',
        }
        for k_json, k_env in mapping.items():
            val = str(Key.get(k_json, '')).strip()
            if val:
                os.environ[k_env] = val
                masked = (val[:4] + '...' + val[-4:]) if 'KEY' in k_env else val
                print(f"Loaded {k_env}: {masked}")

    else:
        # If no file, keep behavior: prompt for DashScope key only
        api_key = getpass.getpass("No Key.json found. Input your DashScope API key: ").strip()
        Key = {"DASHSCOPE_API_KEY": api_key}
        with open(file_name, 'w', encoding='utf-8') as json_file:
            json.dump(Key, json_file, indent=4, ensure_ascii=False)
        os.environ['DASHSCOPE_API_KEY'] = api_key
        print("Created Key.json with DashScope API key.")

    # Apply DashScope SDK key if available
    if 'DASHSCOPE_API_KEY' in os.environ and os.environ['DASHSCOPE_API_KEY']:
        dashscope.api_key = os.environ["DASHSCOPE_API_KEY"]


if __name__ == '__main__':
    load_key()
    import os
    print("The configured API key is:", os.environ['DASHSCOPE_API_KEY'][:4] + "..." + os.environ['DASHSCOPE_API_KEY'][-4:])