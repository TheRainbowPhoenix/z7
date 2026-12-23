"""AGLink 6.1 S7_TCPIP_TIA connect check: python3 aglink_connect.py PORT SERVER_CERT RUNDIR
AGLINK_LIB=path/to/libAGLink40_x64.so  CLS=31 (PLC class of an S7-1500; 20 is not)
Server side: omsp_vplc_host.py --cpu "6ES7 515-2AM02-0AB0" (new --flash dir), or ZOMSP_CPU=... for zOMSp --server.
The Linux library can crash in its log formatter; LD_PRELOAD no-op fwprintf/vfwprintf/wprintf/vwprintf, and retry."""
import ctypes, os, sys, time
port=int(sys.argv[1]); cert=sys.argv[2]; rd=sys.argv[3]
os.makedirs(rd,exist_ok=True)
a=ctypes.CDLL(os.environ['AGLINK_LIB'])
u32=ctypes.c_uint32
def err(rc):
    b=ctypes.create_string_buffer(1024); a.AGL_GetErrorMsg.argtypes=[ctypes.c_int32,ctypes.c_char_p,u32]
    return 'rc=%d %s'%(rc,b.value.decode('latin1') if a.AGL_GetErrorMsg(rc,b,1024)==0 else '')
a.AGL_SetParaPath.argtypes=[ctypes.c_char_p]; a.AGL_SetParaPath(rd.encode())
a.AGL_SetDevType(0,21)
r=bytearray(2048)
r[0:4]=(8000).to_bytes(4,'little'); r[8]=int(os.environ.get("CLS","31")); r[32:41]=b'127.0.0.1'
r[16]=int(os.environ.get("CT","0")); r[96:100]=(4).to_bytes(4,'little'); r[100:102]=port.to_bytes(2,'little'); r[108:112]=(1).to_bytes(4,'little')
a.AGL_SetParas.argtypes=[u32,ctypes.c_int,ctypes.c_char_p,u32]; a.AGL_SetParas(0,21,bytes(r),2048)
a.AGL_SSL_Init()
a.AGL_SSL_AddTrustedCertificateFromPEMFile.argtypes=[ctypes.c_char_p]; a.AGL_SSL_AddTrustedCertificateFromPEMFile(cert.encode())
rc=a.AGL_OpenDevice(0); print('OpenDevice',err(rc),flush=True)
cid=u32(0)
a.AGL_PLCConnect.argtypes=[u32,u32,ctypes.POINTER(u32),ctypes.c_void_p,ctypes.c_void_p]
rc=a.AGL_PLCConnect(0,0,ctypes.byref(cid),1,None); print('PLCConnect',err(rc),hex(cid.value),flush=True)
os._exit(0 if rc==0 else 2)
