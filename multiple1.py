import os
from dataclasses import dataclass
import json
from pathlib import Path
from pprint import pprint
import shutil
import sys
from datargs import parse

import ocfl
from ocfl.storage_root import StorageRoot, StorageRootException
from ocfl.layout_registry import get_layout
from ocfl.layout_0002_flat_direct import Layout_0002_Flat_Direct
from ocfl.validation_logger import ValidationLogger
from ocfl.object import Object
from ocfl.inventory_validator import InventoryValidator

import uuid
import hashlib
from datetime import datetime, timezone

import pytz
from faker import Faker
fake = Faker()
utc_tz = pytz.utc


def create_uuid_from_string(val: str):
    hex_string = hashlib.md5(val.encode("UTF-8")).hexdigest()
    return uuid.UUID(hex=hex_string)


@dataclass  # or @attr.s(auto_attribs=True)
class Args:
    url: str
    output_path: Path
    verbose: bool
    retries: int = 3


def main():
    # args = parse(Args)
    # print(args)

    d = get_layout("0002-flat-direct-storage-layout")
    store = StorageRoot(root="./tmp/ocfl-root",
                        layout_name="0002-flat-direct-storage-layout")

    # store.initialize()

    output_path = Path("./tmp/scratch")
    prep_path = Path("./tmp/prep")

    # alternate_identifiers = []
    # for line in sys.stdin:
    #     alternate_identifiers.append(line.strip())
    # possibles = fake.random_choices(alternate_identifiers)

    alternate_identifier = "clark1ic:000074519:39015091184575"
    identifier = str(create_uuid_from_string(alternate_identifier))
    identifier = "a7142f75-65f9-fd1b-334b-8badba131aa7"
    identifier = "a3df71a1-cebf-70e0-f1f9-fd8f2cd617c2"
    identifier = "a517e69a-906d-8e94-ad9e-9b4b93414b48"
    identifier = "ea3cb983-749c-8e55-a3c3-c2ce8704f626"

    shutil.rmtree(prep_path, ignore_errors=True)
    shutil.rmtree(output_path, ignore_errors=True)

    prep_path.mkdir()
    output_path.mkdir()

    ocfl_object_path = Path(store.root) / store.object_path(identifier)
    
    print("::", ocfl_object_path)
    
    obj = ocfl.Object(identifier=str(identifier), path=str(ocfl_object_path))

    staging_object_path = prep_path / obj.id
    staging_object_path.mkdir()
    staging_obj = ocfl.Object(identifier=str(identifier), path=str(staging_object_path))
    staging_obj.write_object_declaration()

    print("->", staging_object_path)

    workspace_path = output_path / str(fake.uuid4())
    workspace_path.mkdir()

    inv = obj.parse_inventory()
    objver = inv.version_directories[-1]
    metadata = obj.extract_file(objdir=str(ocfl_object_path),
                                version=objver,
                                logical_path="metadata.json",
                                dstdir=str(workspace_path))

    metadata_data = json.loads((workspace_path / "metadata.json").read_text())
    metadata_data['ack'] = fake.hexify('^^:^^:^^:^^:^^:^^')
    metadata_data['ack_date'] = datetime.now(timezone.utc).isoformat()

    (workspace_path / "metadata.json").write_text(
        json.dumps(metadata_data)
    )

    (workspace_path / "abstract.txt").write_text(
        "\n".join(fake.paragraphs(nb=5))
    )

    metadata = ocfl.VersionMetadata(created=fake.iso8601(tzinfo=utc_tz))

    nv = obj.start_new_version(
        objdir=str(ocfl_object_path),
        srcdir=str(workspace_path.resolve()),
        metadata=metadata,
        carry_content_forward=True,
        overwrite_content=True
    )

    nv.add_from_srcdir()
    staging_obj.write_new_version(nv)

    print(nv.inventory.as_json())

    Path(staging_object_path / "v1").symlink_to((ocfl_object_path / "v1").resolve())

    ### print("-- STEP 1--"); sys.exit()

    workspace_path = output_path / str(fake.uuid4())
    workspace_path.mkdir()

    ## inv = staging_obj.parse_inventory()
    (workspace_path / "biography.txt").write_text(
        "\n".join(fake.paragraphs(nb=5))
    )

    metadata = ocfl.VersionMetadata(created=fake.iso8601(tzinfo=utc_tz))

    nv = staging_obj.start_new_version(
        objdir=str(staging_object_path),
        srcdir=str(workspace_path.resolve()),
        metadata=metadata,
        carry_content_forward=True,
        overwrite_content=True
    )

    nv.add_from_srcdir()
    staging_obj.write_new_version(nv)

    staging_inv = staging_obj.parse_inventory()
    # should calculate this
    staging_import_path = staging_object_path # / "v2" / "content"


    # files_to_commit = []
    # for objver in staging_inv.version_directories:
    #     if ( staging_object_path / objver ).is_symlink(): continue
    #     for root, dirs, files in ( staging_object_path / objver / "content" ).walk():
    #         for file_ in files:
    #             files_to_commit.append((root / file_).relative_to(staging_object_path))
    #             print("<-", files_to_commit[-1])

    # ## this is different, but we don't need to do this
    # files_to_commit = []
    # stored_versions = inv.version_numbers
    # print(inv.version_numbers)
    # for vN in staging_inv.version_numbers:
    #     if vN in stored_versions: continue
    #     ver = inv.version(vN)
    #     for 

    files_to_commit = []
    staged_versions_directories = [ vdir for vdir in staging_inv.version_directories if not vdir in inv.version_directories ]
    vN = staging_inv.version(staging_inv.version_directories[-1])
    for logical_path in vN.logical_paths:
        content_path = vN.content_path_for_logical_path(logical_path)
        if not content_path.startswith(tuple(staged_versions_directories)): continue
        print("importing", logical_path, "<-", content_path)
        files_to_commit.append(Path(content_path))

    # print(files_to_commit); sys.exit()

    # objver = staging_inv.version_directories[-1]
    # for content_path in staging_inv.content_paths:
    #     if not content_path.startswith(objver):
    #         continue
    #     print("importing", content_path, "->", objver)


    # print("-PART TWO-"); sys.exit()

    contact = fake.ascii_email()
    metadata = ocfl.VersionMetadata(created=fake.iso8601(tzinfo=utc_tz),
                                    message=fake.sentence(),
                                    name=contact,
                                    address=contact)

    nv = obj.start_new_version(
        objdir=str(ocfl_object_path),
        srcdir=str(staging_import_path.resolve()),
        carry_content_forward=True,
        overwrite_content=True,
        metadata=metadata
    )

    print(nv.inventory.as_json())
    
    ### nv.add_from_srcdir()
    for file_ in files_to_commit:
        content_file_path = os.path.join(nv.inventory.head, nv.content_directory, file_.name)
        print(":: adding", file_.name, "<-", file_, "->", content_file_path)
        nv.add(str(file_), file_.name, content_file_path)
    
    obj.write_new_version(nv)

    print(":: updated", ocfl_object_path)

    print("-30-")


if __name__ == "__main__":
    main()
