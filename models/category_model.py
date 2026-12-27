from bson import ObjectId
from models.database import Database


_UNSET = object()


class CategoryModel:
    def __init__(self):
        self.collection = Database().categories

    def create(self, name: str, parent_id: ObjectId | None = None) -> ObjectId:
        return self.collection.insert_one(
            {"name": name, "parent_id": parent_id}
        ).inserted_id

    def get_all(self):
        return list(self.collection.find().sort("name", 1))

    def get_children(self, parent_id=None):
        return list(self.collection.find({"parent_id": parent_id}).sort("name", 1))

    def get_by_id(self, category_id: ObjectId):
        return self.collection.find_one({"_id": category_id})

    def get_by_name(self, name: str):
        return self.collection.find_one({"name": name})

    def get_descendant_ids(self, category_id: ObjectId) -> list[ObjectId]:
        result = []
        queue = [category_id]
        while queue:
            current = queue.pop(0)
            for child in self.get_children(current):
                cid = child["_id"]
                if cid not in result:
                    result.append(cid)
                    queue.append(cid)
        return result

    def update(self, category_id: ObjectId, name: str, parent_id=_UNSET):
        fields = {"name": name}
        if parent_id is not _UNSET:
            fields["parent_id"] = parent_id
        return self.collection.update_one(
            {"_id": category_id}, {"$set": fields}
        )

    def set_children_parent_root(self, category_id: ObjectId):
        return self.collection.update_many(
            {"parent_id": category_id}, {"$set": {"parent_id": None}}
        )

    def delete(self, category_id: ObjectId):
        return self.collection.delete_one({"_id": category_id})

    def count(self):
        return self.collection.count_documents({})
