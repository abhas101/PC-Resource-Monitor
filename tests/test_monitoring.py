from unittest.mock import patch
import psutil
from app.core import cpu, memory, disk, gpu, processes
from app.core.network import NetworkSampler
from app.utils.formatting import bytes_human, speed_human, duration_human, percent

def test_cpu_metrics_have_expected_shape():
    with patch('app.core.cpu.psutil.cpu_percent', side_effect=[12.5,[10,15]]), patch('app.core.cpu.psutil.cpu_count', side_effect=[8,4]), patch('app.core.cpu.psutil.cpu_freq', return_value=None):
        result=cpu.collect()
    assert result['percent']==12.5 and result['per_core']==[10,15] and result['logical']==8 and result['physical']==4

def test_memory_collection():
    result=memory.collect()
    assert result['total']>0 and 0<=result['percent']<=100 and result['available']>=0

def test_disk_usage_collection():
    result=disk.collect()
    assert 'drives' in result and result['read_bps']>=0 and result['write_bps']>=0

def test_network_speed_calculation():
    sampler=NetworkSampler()
    sampler.previous={'Ethernet': psutil._common.snetio(100,200,1,2,0,0,0,0)}
    with patch('app.core.network.psutil.net_io_counters', side_effect=[{'Ethernet':psutil._common.snetio(1100,700,1,2,0,0,0,0)},psutil._common.snetio(1100,700,1,2,0,0,0,0)]), patch('app.core.network.psutil.net_if_stats',return_value={'Ethernet':type('S',(),{'isup':True})()}):
        value=sampler.collect(2)
    assert value['active']['upload_bps']==500 and value['active']['download_bps']==250

def test_gpu_unavailable_is_reported_without_exception():
    with patch.dict('sys.modules', {'pynvml': None}):
        result=gpu.collect()
    assert result['available'] is False and 'reason' in result

def test_gpu_handles_no_devices():
    class Nvml:
        def nvmlInit(self): pass
        def nvmlDeviceGetCount(self): return 0
        def nvmlShutdown(self): pass
    import sys
    with patch.dict(sys.modules, {'pynvml':Nvml()}): result=gpu.collect()
    assert result=={'available':False,'reason':'No NVIDIA GPU detected.'}

def test_process_enumeration_shape():
    rows=processes.collect(limit=10)
    assert len(rows)<=10
    assert all({'pid','name','cpu','memory'}<=row.keys() for row in rows)

def test_formatters():
    assert bytes_human(1024)=='1.0 KB'
    assert speed_human(0)=='0.0 B/s'
    assert duration_human(3661)=='01:01:01'
    assert percent(None)=='Unavailable'

def test_monitor_worker_emits_snapshot_without_blocking_ui():
    from PySide6.QtCore import QCoreApplication
    from app.core.monitor import MonitorWorker
    app=QCoreApplication.instance() or QCoreApplication([])
    worker=MonitorWorker(100)
    with patch('app.core.monitor.cpu.collect',return_value={'percent':0,'per_core':[]}), patch('app.core.monitor.memory.collect',return_value={'percent':0}), patch('app.core.monitor.gpu.collect',return_value={'available':False,'reason':'unsupported'}), patch('app.core.monitor.disk.collect',return_value={'io':None}), patch.object(worker._network,'collect',return_value={'interfaces':[],'active':None}), patch('app.core.monitor.processes.collect',return_value=[]), patch('app.core.monitor.system_info.collect',return_value={}):
        observed=[]; worker.snapshot.connect(observed.append); worker.start()
        from PySide6.QtCore import QEventLoop,QTimer
        loop=QEventLoop(); QTimer.singleShot(800,loop.quit); loop.exec(); worker.stop()
    assert observed and 'cpu' in observed[0] and 'memory' in observed[0]
