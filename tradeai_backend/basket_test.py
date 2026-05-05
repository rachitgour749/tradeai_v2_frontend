import requests

base_url = 'http://127.0.0.1:8000/api/prod/basket/data/'

post_data = {
    'name': 'eh', # unique
    'weightage': 10,
    'weightage_type': 'psych',
    'used_margin': 50,
    'created_by': 'Rampal singh',
    'modified_by': 'Rampal singh'
}

put_data = {
    'name': 'eh', # unique
    'weightage': 15,
    'weightage_type': 'phew',
    'used_margin': 60,
    'modified_by': 'Brahmpal singh'
}

delete_data = {
    'name': 'eh' # unique
}



# response_post = requests.post(base_url, data=post_data)
# print(response_post.json())
response_get = requests.get(base_url)
print(response_get.json())
#
# response_post = requests.post(base_url, data=post_data)
# print(response_post.json())
#
# response_put = requests.put(base_url, data=put_data)
# print(response_put.json())
#
# response_delete = requests.delete(base_url, data=delete_data)
# print(response_delete.json())
