import pandas as pd

#way to file
users_file = "Jobs To Be Done aktivni uživatelé_2025-09-19_15-24.xlsx"
objects_file = "Jobs To Be Done vytvořené objekty_2025-09-19_15-24.xlsx"

# month from were start
start_from = pd.to_datetime("2025-02-01")

# download tabls
users = pd.read_excel(users_file)
objects = pd.read_excel(objects_file)

# sort by data
users["mesic"] = pd.to_datetime(users["mesic"])
objects["mesic"] = pd.to_datetime(objects["mesic"])

# filtring
users_filtered = users[users["mesic"] >= start_from]
objects_filtered = objects[objects["mesic"] >= start_from]

# sort by active user
active_users = (
    users_filtered
    .groupby(["instance", "mesic"])["user_id"]
    .nunique()
    .reset_index()
    .rename(columns={"user_id": "active_users"})
)

# finding avg user
avg_users = (
    active_users
    .groupby("instance")["active_users"]
    .mean()
    .reset_index()
    .rename(columns={"active_users": "avg_users"})
)

#finding avg objects
avg_objects = (
    objects_filtered
    .groupby(["instance", "popis"])["pocet"]
    .mean()
    .reset_index()
    .rename(columns={"pocet": "avg_objects"})
)

# connecting avg user with avg obj
merged = avg_objects.merge(avg_users, on="instance", how="left")

# calculated how many objects there are per user
merged["objects_per_user"] = merged["avg_objects"] / merged["avg_users"]

# creating row, colums
wide = merged.pivot(
    index="instance",
    columns="popis",
    values="objects_per_user"
)

# move the instance back to a regular column
wide = wide.reset_index()

# adding avg_user to table
final_df = wide.merge(avg_users, on="instance", how="left")

# round the average number of users to the nearest whole number.
final_df["avg_users_rounded"] = final_df["avg_users"].round().astype("Int64")

# collect the required order of columns
object_cols = [c for c in final_df.columns 
               if c not in ("instance", "avg_users", "avg_users_rounded")]

cols = ["instance", "avg_users_rounded"] + object_cols

final_df = final_df[cols]

output_file = "navigo_result.xlsx"
final_df.to_excel(output_file, index=False)
print("file saved as:", output_file)


