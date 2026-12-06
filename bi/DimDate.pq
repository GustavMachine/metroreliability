let
 Source = Csv.Document(File.Contents(ExportFolder & "/dim_date.csv"),[Delimiter=",",Encoding=65001]),
 Headers = Table.PromoteHeaders(Source,[PromoteAllScalars=true]),
 Typed = Table.TransformColumnTypes(Headers,{{"date_key",type date}},"en-US")
in Typed
