JSON.stringify(document.cookie.split(";").map(function(c){return c.split("=")[0].trim()}))
