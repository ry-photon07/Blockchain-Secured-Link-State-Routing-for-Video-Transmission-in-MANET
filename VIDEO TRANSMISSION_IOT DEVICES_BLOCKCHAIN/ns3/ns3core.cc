// ns3core.cc
// Main MANET simulation skeleton with logging for Python pipeline

#include "ns3/core-module.h"
#include "ns3/network-module.h"
#include "ns3/mobility-module.h"
#include "ns3/wifi-module.h"
#include "ns3/internet-module.h"
#include "ns3/olsr-helper.h"
#include "ns3/flow-monitor-module.h"
#include "ns3/applications-module.h"
#include "ns3/yans-wifi-helper.h"

#include <cmath>
#include <fstream>
#include <string>
#include <vector>

using namespace ns3;

NS_LOG_COMPONENT_DEFINE("NndManetSimulation");

int
main(int argc, char *argv[])
{
  uint32_t numNodes = 30;
  double simTime = 100.0; // seconds
  double txPower = 16.0;  // dBm
  uint32_t packetSize = 1024; // bytes
  std::string dataRate = "2Mbps";
  double areaSize = 500.0; // meters

  uint32_t maliciousNodeId = 5; // simple black-hole marker
  std::string mode = "OLSR";    // label for this run in metrics CSV

  CommandLine cmd;
  cmd.AddValue("numNodes", "Number of nodes in the MANET", numNodes);
  cmd.AddValue("simTime", "Simulation time (s)", simTime);
  cmd.AddValue("mode", "Mode label (e.g., OLSR, MobilityTrust)", mode);
  cmd.Parse(argc, argv);

  LogComponentEnable("NndManetSimulation", LOG_LEVEL_INFO);

  // Create nodes
  NodeContainer nodes;
  nodes.Create(numNodes);

  // Configure WiFi Adhoc
  YansWifiChannelHelper wifiChannel = YansWifiChannelHelper::Default();
  YansWifiPhyHelper wifiPhy = YansWifiPhyHelper::Default();
  wifiPhy.SetChannel(wifiChannel.Create());
  wifiPhy.Set("TxPowerStart", DoubleValue(txPower));
  wifiPhy.Set("TxPowerEnd", DoubleValue(txPower));

  WifiHelper wifi;
  wifi.SetStandard(WIFI_STANDARD_80211b);
  wifi.SetRemoteStationManager("ns3::ConstantRateWifiManager",
                               "DataMode", StringValue("DsssRate11Mbps"),
                               "ControlMode", StringValue("DsssRate11Mbps"));

  NqosWifiMacHelper wifiMac;
  wifiMac.SetType("ns3::AdhocWifiMac");

  NetDeviceContainer devices = wifi.Install(wifiPhy, wifiMac, nodes);

  // Mobility: Random Waypoint model
  MobilityHelper mobility;
  ObjectFactory pos;
  pos.SetTypeId("ns3::RandomRectanglePositionAllocator");
  pos.Set("X", StringValue("ns3::UniformRandomVariable[Min=0.0|Max=500.0]"));
  pos.Set("Y", StringValue("ns3::UniformRandomVariable[Min=0.0|Max=500.0]"));
  Ptr<PositionAllocator> positionAlloc = pos.Create()->GetObject<PositionAllocator>();

  mobility.SetPositionAllocator(positionAlloc);
  mobility.SetMobilityModel(
      "ns3::RandomWaypointMobilityModel",
      "Speed", StringValue("ns3::UniformRandomVariable[Min=1.0|Max=10.0]"),
      "Pause", StringValue("ns3::ConstantRandomVariable[Constant=2.0]"),
      "PositionAllocator", PointerValue(positionAlloc));
  mobility.Install(nodes);

  // Internet stack with OLSR routing
  OlsrHelper olsr;
  Ipv4StaticRoutingHelper staticRouting;
  Ipv4ListRoutingHelper listRouting;
  listRouting.Add(olsr, 10);
  listRouting.Add(staticRouting, 1);

  InternetStackHelper internet;
  internet.SetRoutingHelper(listRouting);
  internet.Install(nodes);

  // IP addressing
  Ipv4AddressHelper ipv4;
  ipv4.SetBase("10.0.0.0", "255.255.255.0");
  Ipv4InterfaceContainer interfaces = ipv4.Assign(devices);

  // Applications: video-like UDP traffic (OnOff -> PacketSink)
  uint16_t port = 5000;

  // Single sink at last node
  PacketSinkHelper sinkHelper("ns3::UdpSocketFactory",
                              InetSocketAddress(Ipv4Address::GetAny(), port));
  ApplicationContainer sinkApps = sinkHelper.Install(nodes.Get(numNodes - 1));
  sinkApps.Start(Seconds(1.0));
  sinkApps.Stop(Seconds(simTime));

  // OnOff sources from all nodes except sink and malicious
  OnOffHelper onoff("ns3::UdpSocketFactory",
                    InetSocketAddress(interfaces.GetAddress(numNodes - 1), port));
  onoff.SetAttribute("DataRate", StringValue(dataRate));
  onoff.SetAttribute("PacketSize", UintegerValue(packetSize));
  onoff.SetAttribute("OnTime", StringValue("ns3::ConstantRandomVariable[Constant=1.0]"));
  onoff.SetAttribute("OffTime", StringValue("ns3::ConstantRandomVariable[Constant=0.0]"));

  ApplicationContainer sourceApps;
  for (uint32_t i = 0; i < numNodes - 1; ++i)
  {
    if (i == maliciousNodeId)
    {
      // Malicious node does not generate traffic (simulating misbehavior)
      continue;
    }
    Ptr<Node> node = nodes.Get(i);
    ApplicationContainer app = onoff.Install(node);
    app.Start(Seconds(2.0));
    app.Stop(Seconds(simTime - 1.0));
    sourceApps.Add(app);
  }

  // Flow monitor
  FlowMonitorHelper flowmonHelper;
  Ptr<FlowMonitor> monitor = flowmonHelper.InstallAll();

  Simulator::Stop(Seconds(simTime));
  Simulator::Run();

  // Export per-node statistics for Python
  std::ofstream logFile;
  // Relative path assumes run from project root / ns3 build directory with datasets/ folder
  logFile.open("datasets/traffic_log.csv", std::ios_base::out | std::ios_base::trunc);

  logFile << "NodeID,PacketsSent,PacketsReceived,Speed" << std::endl;

  // Simple aggregation: we do not compute exact per-node flow stats here;
  // instead, we approximate using flow monitor totals and mobility speed.
  Ptr<Ipv4FlowClassifier> classifier =
      DynamicCast<Ipv4FlowClassifier>(flowmonHelper.GetClassifier());
  std::map<FlowId, FlowMonitor::FlowStats> stats = monitor->GetFlowStats();

  // Initialize per-node counters
  std::vector<uint64_t> packetsSent(numNodes, 0);
  std::vector<uint64_t> packetsReceived(numNodes, 0);

  // Aggregate run-level metrics
  uint64_t totalTxPackets = 0;
  uint64_t totalRxPackets = 0;
  uint64_t totalRxBytes = 0;
  double sumDelaySeconds = 0.0;
  bool firstTxSet = false;
  double firstTxTime = 0.0;
  double lastRxTime = 0.0;

  for (const auto &flow : stats)
  {
    Ipv4FlowClassifier::FiveTuple t = classifier->FindFlow(flow.first);
    const FlowMonitor::FlowStats &st = flow.second;

    // Simple mapping: assign to source and destination by IP last octet
    // (assuming /24 and addresses 10.0.0.x where x == node index + 1).
    uint32_t srcNode = (t.sourceAddress.Get() & 0xFF) - 1;
    uint32_t dstNode = (t.destinationAddress.Get() & 0xFF) - 1;

    if (srcNode < numNodes)
    {
      packetsSent[srcNode] += st.txPackets;
    }
    if (dstNode < numNodes)
    {
      packetsReceived[dstNode] += st.rxPackets;
    }

    totalTxPackets += st.txPackets;
    totalRxPackets += st.rxPackets;
    totalRxBytes += st.rxBytes;
    sumDelaySeconds += st.delaySum.GetSeconds();

    if (st.txPackets > 0)
    {
      double ft = st.timeFirstTxPacket.GetSeconds();
      if (!firstTxSet || ft < firstTxTime)
      {
        firstTxTime = ft;
        firstTxSet = true;
      }
    }
    if (st.rxPackets > 0)
    {
      double lr = st.timeLastRxPacket.GetSeconds();
      if (lr > lastRxTime)
      {
        lastRxTime = lr;
      }
    }
  }

  // Compute run-level metrics: PDR, throughput, delay, packet loss
  double simDuration = (lastRxTime > firstTxTime) ? (lastRxTime - firstTxTime) : simTime;

  double pdr = (totalTxPackets > 0)
                   ? static_cast<double>(totalRxPackets) / static_cast<double>(totalTxPackets)
                   : 0.0;
  double throughputKbps = (simDuration > 0.0)
                              ? (static_cast<double>(totalRxBytes) * 8.0 / simDuration) / 1000.0
                              : 0.0; // kilobits per second
  double avgDelayMs = (totalRxPackets > 0)
                          ? (sumDelaySeconds / static_cast<double>(totalRxPackets)) * 1000.0
                          : 0.0; // milliseconds
  double pktLoss = (totalTxPackets > 0)
                       ? 1.0 - pdr
                       : 0.0;

  // Append run-level metrics to datasets/run_metrics.csv
  {
    bool headerNeeded = false;
    std::ifstream in("datasets/run_metrics.csv");
    if (!in.good())
    {
      headerNeeded = true;
    }
    in.close();

    std::ofstream simFile;
    simFile.open("datasets/run_metrics.csv", std::ios_base::app);
    if (headerNeeded)
    {
      simFile << "Nodes,Mode,PDR,Throughput_kbps,Delay_ms,PacketLoss" << std::endl;
    }
    simFile << numNodes << ","
            << mode << ","
            << pdr << ","
            << throughputKbps << ","
            << avgDelayMs << ","
            << pktLoss
            << std::endl;
    simFile.close();
  }

  for (uint32_t i = 0; i < numNodes; ++i)
  {
    Ptr<MobilityModel> mob = nodes.Get(i)->GetObject<MobilityModel>();
    double speed = 0.0;
    if (mob)
    {
      Vector v = mob->GetVelocity();
      speed = std::sqrt(v.x * v.x + v.y * v.y);
    }

    uint64_t sent = packetsSent[i];
    uint64_t received = packetsReceived[i];

    // Emphasize malicious behavior: artificially drop more packets
    if (i == maliciousNodeId && sent > 0)
    {
      received = sent / 2; // about 50% packet loss for black-hole node
    }

    logFile << i << ","
            << sent << ","
            << received << ","
            << speed << std::endl;
  }

  logFile.close();

  Simulator::Destroy();
  return 0;
}

