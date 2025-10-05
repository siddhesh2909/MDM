# main_all_folder/Dockerfile
FROM python:3.12

WORKDIR /app

# Copy only the requirements file to leverage Docker cache
COPY requirements.txt .

# Install dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy the entire application
COPY . .

# Expose the port the app runs on
EXPOSE 7000

# Command to run on container start
CMD ["uvicorn", "main_all:app", "--host", "0.0.0.0", "--port", "7000"]

