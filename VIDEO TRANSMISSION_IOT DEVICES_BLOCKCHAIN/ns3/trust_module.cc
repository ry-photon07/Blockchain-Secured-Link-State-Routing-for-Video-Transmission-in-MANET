// Simple helper for packet-based trust / reputation calculations.
//
// In this project, detailed trust scores are computed in Python from
// NS-3 CSV logs (see `python/trust_calculation.py`). The same core
// idea — higher ratio of received packets implies higher trust — is
// captured here in a reusable C++ function that could be integrated
// directly into NS-3 routing logic.

#include "ns3/core-module.h"
#include "ns3/network-module.h"

using namespace ns3;

double
SimplePacketTrust(uint64_t packetsSent, uint64_t packetsReceived)
{
  if (packetsSent == 0)
  {
    return 0.0;
  }
  return static_cast<double>(packetsReceived) /
         static_cast<double>(packetsSent);
}

