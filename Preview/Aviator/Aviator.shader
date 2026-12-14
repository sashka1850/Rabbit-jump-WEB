// Rabbit Jump uses the Built-in Render Pipeline. The FBX carries sRGB vertex colours.
// A camera-relative studio light keeps the face readable in an unlit 2D scene.
Shader "Rabbit Jump/Aviator"
{
    SubShader
    {
        Tags { "RenderType"="Opaque" "Queue"="Geometry" }
        Pass
        {
            Cull Off
            ZWrite On
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "UnityCG.cginc"

            struct Vertex
            {
                float4 position : POSITION;
                float3 normal : NORMAL;
                fixed4 color : COLOR;
            };
            struct Interpolators
            {
                float4 position : SV_POSITION;
                half3 normal : TEXCOORD0;
                fixed3 color : COLOR0;
            };

            Interpolators vert(Vertex v)
            {
                Interpolators o;
                o.position = UnityObjectToClipPos(v.position);
                o.normal = mul((float3x3)UNITY_MATRIX_V, UnityObjectToWorldNormal(v.normal));
                o.color = v.color.rgb;
                return o;
            }
            fixed4 frag(Interpolators input) : SV_Target
            {
                half3 n = normalize(input.normal);
                half key = saturate(.39h + .61h * dot(n, half3(.46h,.696h,.55h)));
                half rim = saturate(dot(n, half3(-.72h,.6h,-.32h)));
                half edge = pow(1.0h - saturate(n.z), 3.0h);
                half bounce = saturate(-n.y);
                half specular = pow(saturate(dot(n, half3(.265h,.39h,.882h))), 32.0h);
                half3 light = half3(171,165,193) + key * half3(107,101,68)
                    + rim * half3(27,24,18) + bounce * bounce * half3(42,25,12);
                half3 sheen = (.22h*edge + .4h*rim*rim + .16h*specular) * half3(100,87,73);
                half3 rgb = saturate((input.color * light + sheen) / 255.0h);
                #ifndef UNITY_COLORSPACE_GAMMA
                rgb = GammaToLinearSpace(rgb);
                #endif
                return fixed4(rgb,1);
            }
            ENDCG
        }
    }
}
