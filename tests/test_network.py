"""Rules our network must always follow, checked before anything reaches AWS."""

from pathlib import Path

from cfnlint.decode import cfn_yaml

TEMPLATE = Path(__file__).parent.parent / "templates" / "network.yaml"
RESOURCES = cfn_yaml.load(str(TEMPLATE))["Resources"]
WHOLE_INTERNET = {"0.0.0.0/0", "::/0"}


def of_type(name):
    return {
        key: item["Properties"]
        for key, item in RESOURCES.items()
        if item["Type"] == f"AWS::EC2::{name}"
    }


def open_to_internet(rule):
    return bool({rule.get("CidrIp"), rule.get("CidrIpv6")} & WHOLE_INTERNET)


def test_private_subnets_have_no_road_to_the_internet():
    tables_with_a_road = {
        route["RouteTableId"]["Ref"]
        for route in of_type("Route").values()
        if {route.get("DestinationCidrBlock"), route.get("DestinationIpv6CidrBlock")}
        & WHOLE_INTERNET
    }
    table_of = {
        link["SubnetId"]["Ref"]: link["RouteTableId"]["Ref"]
        for link in of_type("SubnetRouteTableAssociation").values()
    }
    private = [name for name in of_type("Subnet") if name.startswith("Private")]

    assert len(private) == 2
    for subnet in private:
        assert table_of[subnet] not in tables_with_a_road, f"{subnet} is not private"


def test_only_https_is_open_to_the_internet():
    rules = list(of_type("SecurityGroupIngress").values())
    for group in of_type("SecurityGroup").values():
        rules += group.get("SecurityGroupIngress", [])

    ports = {(r.get("FromPort"), r.get("ToPort")) for r in rules if open_to_internet(r)}
    assert ports == {(443, 443)}


def test_only_the_load_balancer_can_reach_the_app():
    rules = of_type("SecurityGroup")["AppGroup"]["SecurityGroupIngress"]
    assert [rule.get("SourceSecurityGroupId") for rule in rules] == [
        {"Ref": "LoadBalancerGroup"}
    ]
