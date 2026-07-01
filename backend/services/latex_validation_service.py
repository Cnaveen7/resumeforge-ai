import re
from typing import List

class LatexValidationService:
    def __init__(self):
        # Forbidden command patterns (security & vulnerability risks)
        self.forbidden_patterns = [
            r"\\write18",
            r"\\immediate",
            r"\\openout",
            r"\\openin",
            r"\\input\b",
            r"\\include\b",
            r"\\read\b",
            r"\\sys",
            r"\\execute",
        ]

    def validate_latex(self, latex_code: str) -> List[str]:
        """
        Validates a LaTeX string for basic structure, bracket matching, and security.
        Returns:
            List[str] containing validation error messages (empty list if valid).
        """
        errors = []

        if not latex_code or not latex_code.strip():
            return ["LaTeX code is empty."]

        # 1. Security validation: Check for forbidden command executions
        for pattern in self.forbidden_patterns:
            if re.search(pattern, latex_code, re.IGNORECASE):
                cmd_match = re.search(pattern, latex_code, re.IGNORECASE).group(0)
                errors.append(f"Security violation: Forbidden LaTeX command '{cmd_match}' detected.")

        # 2. Structural validation: Check document start/end
        if "\\documentclass" not in latex_code:
            errors.append("Missing '\\documentclass' declaration.")
        if "\\begin{document}" not in latex_code:
            errors.append("Missing '\\begin{document}' statement.")
        if "\\end{document}" not in latex_code:
            errors.append("Missing '\\end{document}' statement.")

        # 3. Environment matching (e.g. \begin{itemize} ... \end{itemize})
        begin_matches = re.findall(r"\\begin\{([a-zA-Z*]+)\}", latex_code)
        end_matches = re.findall(r"\\end\{([a-zA-Z*]+)\}", latex_code)

        # Check for matching count of environments
        if len(begin_matches) != len(end_matches):
            errors.append(
                f"Environment imbalance: Found {len(begin_matches)} '\\begin' statements "
                f"but {len(end_matches)} '\\end' statements."
            )
        else:
            # Check LIFO matching order of environments
            env_stack = []
            # Find all begin/end elements in order of occurrence
            all_envs = re.findall(r"\\(begin|end)\{([a-zA-Z*]+)\}", latex_code)
            for action, env_name in all_envs:
                if action == "begin":
                    env_stack.append(env_name)
                elif action == "end":
                    if not env_stack:
                        errors.append(f"Unexpected '\\end{{{env_name}}}' without matching '\\begin'.")
                    else:
                        last_begin = env_stack.pop()
                        if last_begin != env_name:
                            errors.append(
                                f"Environment mismatch: Trying to close '\\end{{{env_name}}}' "
                                f"but active environment is '{last_begin}'."
                            )

            if env_stack:
                errors.append(f"Unclosed environments: {', '.join(env_stack)}")

        # 4. Bracket balancing: curly braces {}
        brace_count = 0
        escaped = False
        for idx, char in enumerate(latex_code):
            # Track escaping using backslash (but note if the backslash is escaped: \\)
            if char == "\\":
                if idx > 0 and latex_code[idx - 1] == "\\":
                    # Double backslash is a newline, not an escape char
                    escaped = not escaped
                else:
                    escaped = True
                continue

            if char == "{" and not escaped:
                brace_count += 1
            elif char == "}" and not escaped:
                brace_count -= 1
                if brace_count < 0:
                    errors.append(f"Unbalanced braces: Extra closed brace '}}' found near index {idx}.")
                    # Reset brace count to continue scanning other errors
                    brace_count = 0

            escaped = False

        if brace_count > 0:
            errors.append(f"Unbalanced braces: {brace_count} unclosed open braces '{{' remaining.")

        return errors

latex_validation_service = LatexValidationService()
