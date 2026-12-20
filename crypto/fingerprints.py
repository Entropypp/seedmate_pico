"""BIP39 -> BIP32 master fingerprint, no embit dependency.

Requires hashlib.sha512 and hashlib.sha256 on the target MicroPython build.
Pure Python secp256k1 and RIPEMD160 are slow; experimental, not audited.
"""
import hashlib
import struct
from binascii import hexlify

P = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEFFFFFC2F
N = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141
G = (55066263022277343669578718895168534326250603453777594175500187360389116729240,
     32670510020758816978083085130507043184471273380659243275938904335757337482424)
MASK = 0xffffffff
R = [0x00000000,0x5a827999,0x6ed9eba1,0x8f1bbcdc,0xa953fd4e]
RP = [0x50a28be6,0x5c4dd124,0x6d703ef3,0x7a6d76e9,0x00000000]
S = ([11,14,15,12,5,8,7,9,11,13,14,15,6,7,9,8],
     [7,6,8,13,11,9,7,15,7,12,15,9,11,7,13,12],
     [11,13,6,7,14,9,13,15,14,8,13,6,5,12,7,5],
     [11,12,14,15,14,15,9,8,9,14,5,6,8,6,5,12],
     [9,15,5,11,6,8,13,12,5,12,13,14,11,8,5,6])
SP = ([8,9,9,11,13,15,15,5,7,7,8,11,14,14,12,6],
      [9,13,15,7,12,8,9,11,7,7,12,7,6,15,13,11],
      [9,7,15,11,8,6,6,14,12,13,5,14,13,13,7,5],
      [15,5,8,11,14,14,6,14,6,9,12,9,12,5,15,8],
      [8,5,12,9,12,5,14,6,8,13,6,5,15,13,11,11])
J = ([0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15],
     [7,4,13,1,10,6,15,3,12,0,9,5,2,14,11,8],
     [3,10,14,4,9,15,8,1,2,7,0,6,13,11,5,12],
     [1,9,11,10,0,8,12,4,13,3,7,15,14,5,6,2],
     [4,0,5,9,7,12,2,10,14,1,3,8,11,6,15,13])
JP = ([5,14,7,0,9,2,11,4,13,6,15,8,1,10,3,12],
      [6,11,3,7,0,13,5,10,14,15,8,12,4,9,1,2],
      [15,5,1,3,7,14,6,9,11,8,12,2,10,0,4,13],
      [8,6,4,1,3,11,15,0,5,12,2,13,9,7,10,14],
      [12,15,10,4,1,5,8,7,6,2,13,14,0,3,9,11])

def _rol(x, n):
    return ((x << n) | (x >> (32-n))) & MASK

def _f(j, x, y, z):
    if j == 0: return x ^ y ^ z
    if j == 1: return (x & y) | (~x & z)
    if j == 2: return (x | ~y) ^ z
    if j == 3: return (x & z) | (y & ~z)
    return x ^ (y | ~z)

def _ripemd160(data):
    # RIPEMD-160, pure Python implementation.
    length = len(data)
    data += b'\x80'
    data += b'\x00' * ((56-len(data)%64)%64)
    data += struct.pack('<Q', length * 8)
    h = [0x67452301,0xefcdab89,0x98badcfe,0x10325476,0xc3d2e1f0]
    for off in range(0, len(data), 64):
        w = struct.unpack('<16I', data[off:off+64])
        a,b,c,d,e = h
        aa,bb,cc,dd,ee = h
        for j in range(80):
            phase = j // 16
            t = (_rol((a + _f(phase,b,c,d) + w[J[phase][j%16]] + R[phase]) & MASK, S[phase][j%16]) + e) & MASK
            a,e,d,c,b = e,d,_rol(c,10),b,t
            t = (_rol((aa + _f(4-phase,bb,cc,dd) + w[JP[phase][j%16]] + RP[phase]) & MASK, SP[phase][j%16]) + ee) & MASK
            aa,ee,dd,cc,bb = ee,dd,_rol(cc,10),bb,t
        t = (h[1] + c + dd) & MASK
        h[1] = (h[2] + d + ee) & MASK
        h[2] = (h[3] + e + aa) & MASK
        h[3] = (h[4] + a + bb) & MASK
        h[4] = (h[0] + b + cc) & MASK
        h[0] = t
    return struct.pack('<5I', *h)

def _add(a, b):
    # Jacobian coordinates (X,Y,Z), infinity Z=0
    if a[2] == 0: return b
    if b[2] == 0: return a
    x1,y1,z1 = a; x2,y2,z2 = b
    z1z1 = z1*z1 % P; z2z2 = z2*z2 % P
    u1 = x1*z2z2 % P; u2 = x2*z1z1 % P
    s1 = y1*z2*z2z2 % P; s2 = y2*z1*z1z1 % P
    if u1 == u2:
        return _double(a) if s1 == s2 else (0,1,0)
    hh = (u2-u1) % P
    rr = (s2-s1) % P
    h2 = hh*hh % P; h3 = h2*hh % P
    x3 = (rr*rr-h3-2*u1*h2) % P
    y3 = (rr*(u1*h2-x3)-s1*h3) % P
    z3 = hh*z1*z2 % P
    return (x3,y3,z3)

def _double(a):
    x,y,z = a
    if z == 0 or y == 0: return (0,1,0)
    yy = y*y % P
    s = 4*x*yy % P
    m = 3*x*x % P
    nx = (m*m-2*s) % P
    ny = (m*(s-nx)-8*yy*yy) % P
    nz = 2*y*z % P
    return (nx,ny,nz)

def _pubkey(secret):
    k = int.from_bytes(secret, 'big')
    if not 1 <= k < N: raise ValueError('Invalid BIP32 master private key')
    result = (0,1,0)
    base = (G[0],G[1],1)
    while k:
        if k & 1: result = _add(result, base)
        base = _double(base)
        k >>= 1
    x,y,z = result
    zi = pow(z, P-2, P)
    x = x*zi*zi % P
    y = y*zi*zi*zi % P
    return bytes((2 | (y & 1),)) + x.to_bytes(32,'big')

def _sha512(data):
    if hasattr(hashlib, "sha512"):
        return hashlib.sha512(data).digest()
    from crypto.sha512._sha512 import sha512
    return sha512(data).digest()

def _hmac512(key, data):
    # SHA512 HMAC block size is 128 bytes.
    if len(key) > 128: key = _sha512(key)
    key = key + b'\x00'*(128-len(key))
    inner = bytes((x ^ 0x36) for x in key)
    outer = bytes((x ^ 0x5c) for x in key)
    return _sha512(outer + _sha512(inner + data))

def _pbkdf2(password, salt, rounds=2048):
    # dklen 64, one HMAC-SHA512 block
    u = _hmac512(password, salt + b'\x00\x00\x00\x01')
    result = bytearray(u)
    for _ in range(1, rounds):
        u = _hmac512(password, u)
        for j in range(64): result[j] ^= u[j]
    return bytes(result)

def fingerprint_from_seed(seed):
    """BIP32 master fingerprint from 16-64 byte BIP39 seed bytes."""
    if not isinstance(seed, (bytes, bytearray)) or not 16 <= len(seed) <= 64:
        raise ValueError('BIP32 seed must be 16-64 bytes')
    master = _hmac512(b'Bitcoin seed', seed)
    public = _pubkey(master[:32])
    return hexlify(_ripemd160(hashlib.sha256(public).digest())[:4]).decode().upper()

def master_fingerprint(words, passphrase=''):
    """BIP32 master fingerprint (8 hex chars), BIP39 English mnemonic.

    NOTE: NFKD normalization of non-ASCII passphrases is not implemented.
    Only ASCII passphrases are supported; no silent wrong fingerprints.
    """
    if len(words) not in (12, 24):
        raise ValueError('Expected 12 or 24 BIP39 words')
    if not isinstance(passphrase, str):
        raise ValueError('Passphrase must be a string')
    mnemonic = ' '.join(words).lower()
    try:
        passphrase_bytes = passphrase.encode('ascii')
        mnemonic_bytes = mnemonic.encode('ascii')
    except UnicodeError:
        raise ValueError('Only ASCII supported; Unicode requires BIP39 NFKD normalization')
    seed = _pbkdf2(mnemonic_bytes, b'mnemonic'+passphrase_bytes)
    return fingerprint_from_seed(seed)
