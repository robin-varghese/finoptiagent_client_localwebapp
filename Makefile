.PHONY: help install run clean

# ====================================================================================
# HELP
# ====================================================================================
help:
	@echo "-------------------------------------------------------------------------"
	@echo "           Makefile for Streamlit AI Agent Client"
	@echo "-------------------------------------------------------------------------"
	@echo "Usage:"
	@echo " make install      -> Install Python dependencies"
	@echo " make run          -> Run the Streamlit application"
	@echo " make clean        -> Clean up Python artifacts"
	@echo "-------------------------------------------------------------------------"

# ====================================================================================
# DEVELOPMENT
# ====================================================================================
install:
	@echo "--> Installing dependencies from requirements.txt"
	pip install -r requirements.txt

run:
	@echo "--> Running Streamlit application"
	streamlit run app.py

clean:
	@echo "--> Cleaning up Python artifacts"
	find . -type f -name "*.py[co]" -delete
	find . -type d -name "__pycache__" -delete