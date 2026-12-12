include("native.jl")
using SHA
@assert VERSION==v"1.11.9"
for (name,expected) in [("coin",[.5,.5]),("bits",fill(.25,4)),("tree-depth",[.5,.125,.0703125,.3046875])]
    ps=fill(.5,name=="coin" ? 1 : name=="bits" ? 2 : 3);g,vars,vals,values,constant=model(name,ps)
    probabilities=[exp(first(logprob_and_score(vals,vars,prob_equals(g,constant(value))))) for value in values]
    @assert all(isapprox.(probabilities,expected;atol=1e-10,rtol=1e-9))
    @assert isapprox(sum(probabilities),1.0;atol=1e-10)
end
x=Var("preflight");vals,derivs=differentiate(Valuation(x=>.3),Derivs((x*x)=>1.0));@assert isapprox(derivs[x],.6;atol=1e-12)
open(joinpath(ROOT,"results","native-preflight.json"),"w") do io;write(io,json(Dict("passed"=>true,"models"=>3,"known_probability_controls"=>10,"elementary_derivative_controls"=>1,"julia_version"=>string(VERSION),"scope"=>"Distribution and elementary AD controls only; no primary estimator comparison"))*"\n");end
println("Native distribution and AD preflight passed")
