let
 Source = Csv.Document(File.Contents(ExportFolder & "/fact_cycle.csv"),[Delimiter=",",Encoding=65001,QuoteStyle=QuoteStyle.Csv]),
 Headers = Table.PromoteHeaders(Source,[PromoteAllScalars=true]),
 Typed = Table.TransformColumnTypes(Headers,{{"cycle_id",Int64.Type},{"segment_id",Int64.Type},{"start",type datetime},{"end",type datetime},{"date_key",type date},{"cycle_seconds",type number},{"loaded_seconds",type number},{"loaded_fraction",type number}},"en-US")
in Typed
