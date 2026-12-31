# Load with: source lab.sh
# "lab" is the AWS command, but it can only talk to the simulator on this computer
lab() {
  env -u AWS_PROFILE -u AWS_SESSION_TOKEN \
    AWS_ACCESS_KEY_ID=practice AWS_SECRET_ACCESS_KEY=practice \
    AWS_DEFAULT_REGION=us-east-1 AWS_PAGER="" \
    aws --endpoint-url http://127.0.0.1:5600 "$@"
}

# Find the real AWS name of something in our template, for example: id_of PublicRoutes
id_of() {
  lab cloudformation describe-stack-resource --stack-name network \
    --logical-resource-id "$1" --query StackResourceDetail.PhysicalResourceId --output text
}

routes_of() {
  lab ec2 describe-route-tables --route-table-ids "$(id_of "$1")" \
    --query 'RouteTables[].Routes[].[DestinationCidrBlock,GatewayId]' --output text
}
