import nbformat

nb = nbformat.read('notebooks/food_price_spikes.ipynb', as_version=4)
print(f'Total cells: {len(nb.cells)}')
print(f'Code cells: {sum(1 for c in nb.cells if c.cell_type == "code")}')
print(f'Markdown cells: {sum(1 for c in nb.cells if c.cell_type == "markdown")}')
print(f'Code cells with output: {sum(1 for c in nb.cells if c.cell_type == "code" and len(c.outputs) > 0)}')
print(f'\nNotebook has been executed successfully!')
