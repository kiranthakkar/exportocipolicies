import oci

# --- Configuration ---
# Replace with your OCI configuration file path and profile
config = oci.config.from_file("~/.oci/config", "DEFAULT")
identity_client = oci.identity.IdentityClient(config)

# --- Functions ---
def get_all_compartments(root_compartment_id):
    """Recursively retrieves all compartments within a tenancy."""
    compartments = []
    list_compartments_response = identity_client.list_compartments(
        compartment_id=root_compartment_id,
        compartment_id_in_subtree=True,
        lifecycle_state="ACTIVE"
    )
    compartments.extend(list_compartments_response.data)
    return compartments

def get_compartment_policies(compartment_id):
    """Retrieves IAM policies for a given compartment."""
    policies = []
    list_policies_response = identity_client.list_policies(
        compartment_id=compartment_id,
        lifecycle_state="ACTIVE"
    )
    policies.extend(list_policies_response.data)
    return policies

# --- Main Script ---
if __name__ == "__main__":
    tenancy_id = config["tenancy"]

    print("Fetching all compartments...")
    all_compartments = get_all_compartments(tenancy_id)
    all_compartments.insert(0, identity_client.get_compartment(tenancy_id).data) # Add root compartment

    print(f"Found {len(all_compartments)} active compartments.")

    exported_policies = {}

    for compartment in all_compartments:
        compartment_name = compartment.name
        compartment_id = compartment.id
        print(f"\nExporting policies for compartment: {compartment_name} ({compartment_id})")

        policies = get_compartment_policies(compartment_id)
        if policies:
            exported_policies[compartment_name] = []
            for policy in policies:
                print(f"  - Policy Name: {policy.name}")
                print(f"    Description: {policy.description}")
                print(f"    Statements:")
                for statement in policy.statements:
                    print(f"      - {statement}")
                exported_policies[compartment_name].append({
                    "name": policy.name,
                    "description": policy.description,
                    "statements": policy.statements
                })
        else:
            print(f"  No active policies found in compartment: {compartment_name}")

    # Optionally, save the exported policies to a file
    # import json
    # with open("oci_iam_policies.json", "w") as f:
    #     json.dump(exported_policies, f, indent=4)
    # print("\nPolicies exported to oci_iam_policies.json")
