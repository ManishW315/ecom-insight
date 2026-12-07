FROM public.ecr.aws/lambda/python:3.13

WORKDIR ${LAMBDA_TASK_ROOT}

# Copy project metadata and application package
COPY pyproject.toml README.md ./

# Install the project and its runtime dependencies
RUN pip install --no-cache-dir .

# Copy project folder
COPY ecom/ ./ecom/

# Lambda handler
CMD ["ecom.handlers.lambda_handler.lambda_handler"]