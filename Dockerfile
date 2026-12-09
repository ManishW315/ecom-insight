FROM public.ecr.aws/lambda/python:3.13

WORKDIR ${LAMBDA_TASK_ROOT}

# Copy project metadata and application package
COPY pyproject.toml README.md ./

# Copy project folder
COPY ecom/ ./ecom/

# Install the project and its runtime dependencies
RUN pip install --no-cache-dir .

# Lambda handler
CMD ["ecom.handlers.lambda_handler.lambda_handler"]