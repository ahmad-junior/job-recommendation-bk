# Code Style

To ensure code quality and maintainability, adhere to the following coding standards:

1. **Project Structure:**
   - Whenever a new app is added, there must be a folder named `api` within it.
   - All viewsets, serializers, and routers related to the app must be defined in this `api` folder.
   - Connect these components inside `job-recommendation-system/router_urls.py`.
   - For example: `job-recommendation-system/api/`, `job-recommendation-system/api/viewsets.py`

2. **Documentation and Comments:**
   - Each function must have a docstring explaining its purpose and usage.
   - Add comments for each complicated line or block of code to enhance readability.
   - #### Docstring Example

   ```python
   def add_numbers(a: int, b: int) -> int:
       """
       Adds two numbers together.

       Args:
           a (int): The first number.
           b (int): The second number.

       Returns:
           int: The sum of the two numbers.
       """
       return a + b
   ```

3. **Type Annotations:**
   - Ensure all functions and methods have appropriate type annotations.
   - #### Type Annotations Example

   ```python
   def greet(name: str) -> str:
       """
       Generates a greeting message.

       Args:
           name (str): The name of the person to greet.

       Returns:
           str: The greeting message.
       """
       return f"Hello, {name}!"
   ```

4. **Testing:**
   - Write unit tests for each function(method, use case), covering all possible use cases.
   - Tests should be comprehensive and aim to cover edge cases and error conditions.
