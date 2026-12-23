#!/usr/bin/env python3

import argparse
import math
import sys
import time

from gz.msgs10.boolean_pb2 import Boolean
from gz.msgs10.entity_factory_pb2 import EntityFactory
from gz.transport13 import Node
from xmacro.xmacro4sdf import XMLMacro4sdf


def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument("--world", required=True)
    parser.add_argument("--name", required=True)
    parser.add_argument("--x", type=float, default=0.0)
    parser.add_argument("--y", type=float, default=0.0)
    parser.add_argument("--z", type=float, default=0.0)
    parser.add_argument("--yaw", type=float, default=0.0)
    parser.add_argument("--xmacro", required=True)
    parser.add_argument("--timeout", type=float, default=60.0)
    return parser.parse_args()


def main():
    args = parse_args()

    xmacro = XMLMacro4sdf()
    xmacro.set_xml_file(args.xmacro)
    xmacro.generate()
    sdf = xmacro.to_string()

    service = "/world/%s/create" % args.world
    node = Node()

    deadline = time.time() + args.timeout
    while time.time() < deadline:
        if service in node.service_list():
            break
        time.sleep(0.5)
    else:
        print("[spawn] service not available: %s" % service, file=sys.stderr)
        print("[spawn] start the world first: ros2 launch strom_sim_gz_resources gz_world.launch.py", file=sys.stderr)
        return 1

    req = EntityFactory()
    req.sdf = sdf
    req.name = args.name
    req.allow_renaming = False
    req.pose.position.x = args.x
    req.pose.position.y = args.y
    req.pose.position.z = args.z
    req.pose.orientation.z = math.sin(args.yaw / 2.0)
    req.pose.orientation.w = math.cos(args.yaw / 2.0)

    rep = Boolean()
    ok, rep = node.request(service, req, EntityFactory, Boolean, int(args.timeout * 1000))
    if not ok:
        print("[spawn] request failed: %s" % service, file=sys.stderr)
        return 1
    print("[spawn] %s at (%.3f, %.3f, %.3f, yaw=%.3f): data=%s"
          % (args.name, args.x, args.y, args.z, args.yaw, rep.data))
    return 0 if rep.data else 1


if __name__ == "__main__":
    sys.exit(main())
