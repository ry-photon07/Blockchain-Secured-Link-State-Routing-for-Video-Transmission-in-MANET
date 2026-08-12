// Helper for custom mobility models or extensions for the NS-3 MANET.
//
// The main simulation (`ns3core.cc`) already configures a RandomWaypoint
// model inline. This file provides a reusable function so alternative
// experiments can plug in different mobility parameters without
// rewriting the core simulation.

#include "ns3/core-module.h"
#include "ns3/mobility-module.h"
#include "ns3/network-module.h"

using namespace ns3;

void
ConfigureRandomWaypointMobility(NodeContainer &nodes,
                                double areaSize,
                                double minSpeed,
                                double maxSpeed,
                                double pauseTime)
{
  MobilityHelper mobility;
  ObjectFactory pos;
  pos.SetTypeId("ns3::RandomRectanglePositionAllocator");
  pos.Set("X", StringValue("ns3::UniformRandomVariable[Min=0.0|Max=500.0]"));
  pos.Set("Y", StringValue("ns3::UniformRandomVariable[Min=0.0|Max=500.0]"));
  Ptr<PositionAllocator> positionAlloc = pos.Create()->GetObject<PositionAllocator>();

  mobility.SetPositionAllocator(positionAlloc);
  std::ostringstream speedStr;
  speedStr << "ns3::UniformRandomVariable[Min=" << minSpeed
           << "|Max=" << maxSpeed << "]";

  std::ostringstream pauseStr;
  pauseStr << "ns3::ConstantRandomVariable[Constant=" << pauseTime << "]";

  mobility.SetMobilityModel("ns3::RandomWaypointMobilityModel",
                            "Speed", StringValue(speedStr.str()),
                            "Pause", StringValue(pauseStr.str()),
                            "PositionAllocator", PointerValue(positionAlloc));

  mobility.Install(nodes);
}

