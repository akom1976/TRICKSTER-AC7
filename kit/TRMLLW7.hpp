#pragma once
#include <AWDLPeerProbe.hpp>
namespace ItlAWDL {
// Caller supplies a validated Ethernet buffer or gets the original builder's error.
// Keep the LLW IPv6 payload, source, destination and existing 12-bit sequence.
inline BuildResult trmBuildLLW(bool enabled, const uint8_t *eth, size_t length,
    const uint8_t *own, uint16_t seq, uint8_t *out, size_t cap, size_t *written) {
    const bool qos = enabled && eth && length >= 14 && !(eth[0] & 1);
    const auto rc = buildPlainDataFrameFromEthernet(eth,length,own,seq,out,
        qos ? (cap >= 2 ? cap-2 : 0) : cap,written);
    if (!qos || rc != BuildResult::Ready) return rc;
    for (size_t i=*written; i>24; --i) out[i+1]=out[i-1];
    out[0]=0x88;
    out[24]=7;
    out[25]=0;
    *written+=2;
    return rc;
}
inline bool trmIsLLW7(const uint8_t *p, size_t n) {
    return p && n>=74 && p[0]==0x88 && !(p[4]&1) && p[24]==7 && !p[25] &&
        p[26]==0xaa && p[27]==0xaa && p[28]==3 && !p[29] && !p[30] &&
        !p[31] && p[32]==0x86 && p[33]==0xdd && validIPv6Payload(p+34,n-34);
}
}
