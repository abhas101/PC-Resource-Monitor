"""Small pyqtgraph hook for the modules used by this 2D dashboard."""
from PyInstaller.utils.hooks import collect_data_files

datas = collect_data_files('pyqtgraph', excludes=['**/examples/*'])
hiddenimports = [
    'pyqtgraph.graphicsItems.ViewBox.axisCtrlTemplate_generic',
    'pyqtgraph.graphicsItems.PlotItem.plotConfigTemplate_generic',
]
excludedimports = ['pyqtgraph.opengl', 'pyqtgraph.examples', 'pyqtgraph.widgets.MatplotlibWidget']
