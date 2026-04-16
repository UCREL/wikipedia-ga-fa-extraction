.PHONY: lint
lint:
	@echo "Linting with Ruff:"
	@uv run ruff check --fix-only coding_style_format_example.py scripts
	@uv run ruff check coding_style_format_example.py scripts
	@echo "Type checking with Ty"
	@uv run ty check coding_style_format_example.py scripts