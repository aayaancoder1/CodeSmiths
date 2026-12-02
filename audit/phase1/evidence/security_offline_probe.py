"""Offline security probes. Executes extracted functions with inert collaborators, no network/DB."""
import ast, asyncio, json, pathlib, uuid
root=pathlib.Path(__file__).resolve().parents[3]
def extracted(path,name,globals_):
 tree=ast.parse((root/path).read_text())
 fn=[n for n in ast.walk(tree) if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and n.name==name][-1]
 fn.decorator_list=[]; fn.returns=None
 for arg in fn.args.args: arg.annotation=None
 fn.args.defaults=[]
 exec(compile(ast.fix_missing_locations(ast.Module(body=[fn],type_ignores=[])),str(path),'exec'),globals_)
 return globals_[name]
async def identities():
 env={'uuid':uuid,'set_current_tenant_id':lambda value:None}
 tenant=extracted(pathlib.Path('backend/app/dependencies/context.py'),'get_tenant_id',env)
 user=extracted(pathlib.Path('backend/app/dependencies/context.py'),'get_user_id',env)
 sample='aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa'
 return {'arbitrary_tenant_uuid_accepted':str(await tenant(sample))==sample,'arbitrary_user_uuid_accepted':str(await user(sample))==sample}
class FakeClient:
 def query_points(self,**kwargs): self.last=kwargs; return type('Result',(),{'points':[]})()
class Adapter:
 def __init__(self): self.client=FakeClient()
env={name:(lambda **kwargs:kwargs) for name in ['Filter','FieldCondition','MatchValue']}
method=extracted(pathlib.Path('backend/embeddings/qdrant_client.py'),'search_embeddings',env)
a=Adapter(); method(a,'audit_only',[0.0],'',3); empty_filter=a.client.last['query_filter']
method(a,'audit_only',[0.0],'tenant-a',3); scoped_filter=a.client.last['query_filter']
coro=identities()
try: coro.send(None)
except StopIteration as completed: result=completed.value
result.update({'empty_tenant_omits_vector_filter':empty_filter is None,'nonempty_tenant_sets_filter':scoped_filter is not None,'scope':'extracted real functions; inert collaborators; not end-to-end exploitation'})
print(json.dumps(result,indent=2))



